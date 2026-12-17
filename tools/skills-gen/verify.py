"""Bankın müstəqil yoxlanması.

1. Struktur: hər trekdə 3 səviyyə × 5 quiz × 20 sual; başlanğıc/orta — 15 qapalı + 5 açıq, irəli — 10 + 10;
   qapalı sualda 5 fərqli variant və düzgün correctIndex; açıq sualda boş olmayan cavab; id-lər və suallar təkrarlanmır.
2. Kod sualları (Python, JavaScript, Java, C++, SQL) generatordakı toplu icraçıdan asılı olmayaraq yenidən işə salınır:
   hər proqram ayrıca prosesdə (C++ ayrıca kompilyasiya ilə) icra olunur.
   - «çıxış» sualı: proqramın çıxışı düzgün variantla (açıq sualda cavabla) üst-üstə düşməlidir;
   - «boşluq» sualı: 5 variantın hər biri yerinə qoyulub işə salınır — hədəf çıxışı yalnız düzgün variant verməlidir.
   C# kodu bu mühitdə icra olunmur: onun cavabları generatorda Java əkizi ilə alınıb.

python3 verify.py
"""
import concurrent.futures as cf
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

from runners import run_sqlite, run_postgres, _norm_sql, run_batch

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "src", "data", "skills")
TRACKS = ["python", "js", "java", "cpp", "csharp", "sql", "html", "css", "logic", "analytic",
          "go", "rust", "php", "ts", "dsa", "oop", "git", "linux", "network", "docker", "excel", "devops"]
# Bu dillərdə kod generatordakı icraçılarla (runners.run_batch) ayrıca yenidən işə salınır.
# bash yalnız git/linux treklərində icra olunur; docker/devops-dakı bash/yaml/dockerfile kodu yalnız göstərilir.
BATCH_LANGS = ("go", "rust", "php", "ts", "excel")
SPLIT = {"beginner": (15, 5), "intermediate": (15, 5), "advanced": (10, 10)}
W = os.path.join(tempfile.gettempdir(), "skills-verify")


def norm(out):
    if out is None:
        return None
    return " ".join(l.rstrip() for l in out.rstrip("\n").split("\n")).strip()


def run_one(lang, code, i):
    d = os.path.join(W, f"{lang}{i}")
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    try:
        if lang == "python":
            open(f"{d}/m.py", "w").write(code)
            r = subprocess.run([sys.executable, f"{d}/m.py"], capture_output=True, text=True, timeout=10)
        elif lang == "js":
            open(f"{d}/m.js", "w").write(code)
            r = subprocess.run(["node", f"{d}/m.js"], capture_output=True, text=True, timeout=10)
        elif lang == "cpp":
            open(f"{d}/m.cpp", "w").write(code)
            c = subprocess.run(["g++", "-std=c++17", "-O0", "-w", "-o", f"{d}/a", f"{d}/m.cpp"], capture_output=True, text=True, timeout=60)
            if c.returncode:
                return None
            r = subprocess.run([f"{d}/a"], capture_output=True, text=True, timeout=10)
        elif lang == "java":
            open(f"{d}/Main.java", "w").write(code)
            c = subprocess.run(["javac", "-nowarn", "-encoding", "UTF-8", "-d", d, f"{d}/Main.java"], capture_output=True, text=True, timeout=120)
            if c.returncode:
                return None
            r = subprocess.run(["java", "-cp", d, "Main"], capture_output=True, text=True, timeout=20)
        else:
            raise ValueError(lang)
    except subprocess.TimeoutExpired:
        return None
    if r.returncode:
        return None
    return norm(r.stdout)


def main():
    errors, jobs, n = [], [], 0
    seen_ids = set()
    files = sorted(f for f in os.listdir(ROOT) if f.endswith(".json"))
    track_keys = {}
    for fn in files:
        tr = fn[:-5].split("-")[0]
        if tr not in TRACKS:
            errors.append(f"{fn}: naməlum trek")
            continue
        data = json.load(open(os.path.join(ROOT, fn), encoding="utf-8"))
        assert [lv["level"] for lv in data["levels"]] == ["beginner", "intermediate", "advanced"], fn
        # eyni trekin bütün dəstləri birlikdə: sual heç bir dəstdə təkrarlanmamalıdır
        keys = track_keys.setdefault(tr, set())
        for lv in data["levels"]:
            nc, no = SPLIT[lv["level"]]
            if len(lv["quizzes"]) != 5:
                errors.append(f"{tr}/{lv['level']}: {len(lv['quizzes'])} quiz")
            for qi, quiz in enumerate(lv["quizzes"]):
                c = sum(q["type"] == "single" for q in quiz)
                o = sum(q["type"] == "open" for q in quiz)
                if (c, o) != (nc, no) or len(quiz) != 20:
                    errors.append(f"{tr}/{lv['level']}/q{qi + 1}: {c} qapalı + {o} açıq")
                for q in quiz:
                    n += 1
                    if q["id"] in seen_ids:
                        errors.append(f"{q['id']}: təkrar id")
                    seen_ids.add(q["id"])
                    k = (q["text"], q.get("code"))
                    if k in keys:
                        errors.append(f"{q['id']}: sual təkrarlanır")
                    keys.add(k)
                    if q["type"] == "single":
                        ops = q["options"]
                        if len(ops) != 5 or len(set(ops)) != 5 or not (0 <= q["correctIndex"] < 5) or any(not str(x).strip() for x in ops):
                            errors.append(f"{q['id']}: variantlar qüsurludur")
                    elif not str(q.get("answer", "")).strip():
                        errors.append(f"{q['id']}: açıq sualın cavabı yoxdur")
                    lang = q.get("lang")
                    if q.get("code") and (lang in ("python", "js", "java", "cpp", "sql") + BATCH_LANGS or (lang == "bash" and tr in ("git", "linux"))):
                        jobs.append(q)
    allk = {}
    for tr, ks in track_keys.items():
        for k in ks:
            if k in allk:
                errors.append(f"{tr} və {allk[k]}: eyni sual iki trekdə var: {k[0][:60]}")
            allk[k] = tr
    print(f"Struktur yoxlandı: {len(files)} fayl, {n} sual, {len(errors)} xəta")

    # ---- kod sualları ----
    progs = []  # (q, alt-index, lang, program)
    for q in jobs:
        lang, code = q["lang"], q["code"]
        m = re.search(r"«(.*)»", q["text"])
        if "___" in code:
            if q["type"] == "single":
                for k, opt in enumerate(q["options"]):
                    progs.append((q, k, lang, code.replace("___", opt)))
            else:
                progs.append((q, 0, lang, code.replace("___", q["answer"])))
        else:
            progs.append((q, None, lang, code))
    sql = [(q, k, p) for q, k, lang, p in progs if lang == "sql"]
    batch = [(q, k, lang, p) for q, k, lang, p in progs if lang in BATCH_LANGS + ("bash",)]
    other = [(q, k, lang, p) for q, k, lang, p in progs if lang != "sql" and lang not in BATCH_LANGS + ("bash",)]
    results = {}
    with cf.ThreadPoolExecutor(max_workers=4) as ex:
        futs = {ex.submit(run_one, lang, p, i): (id(q), k) for i, (q, k, lang, p) in enumerate(other)}
        for f in cf.as_completed(futs):
            results[futs[f]] = f.result()
    for lang in BATCH_LANGS + ("bash",):
        part = [(q, k, p) for q, k, l, p in batch if l == lang]
        if not part:
            continue
        ps = [_excel_from_view(p) for q, k, p in part] if lang == "excel" else [p for q, k, p in part]
        outs = run_batch(lang, ps)
        for (q, k, p), o in zip(part, outs):
            results[(id(q), k)] = (o if lang == "excel" else _join(q, o))
    # SQL: göstərilən kodda cədvəllər şərh kimidir; icra üçün kodun içindəki CREATE/INSERT generatordan gəlmir,
    # ona görə SQL suallarının cədvəl məlumatı şərhdən bərpa olunur.
    sql_progs = [_sql_from_view(p) for q, k, p in sql]
    a = run_sqlite(sql_progs)
    b, _ = run_postgres(sql_progs)
    for (q, k, p), x, y in zip(sql, a, b):
        ok = x is not None and y is not None and _norm_sql(x) == _norm_sql(y)
        results[(id(q), k)] = "; ".join(x.rstrip("\n").split("\n")) if ok else None

    for q in jobs:
        code = q["code"]
        if "___" in code:
            target = re.search(r"«(.*)»", q["text"]).group(1)
            if q["type"] == "single":
                hits = [k for k in range(5) if results.get((id(q), k)) == target]
                if hits != [q["correctIndex"]]:
                    errors.append(f"{q['id']}: boşluq sualı — hədəfi verən variantlar {hits}, açar {q['correctIndex']}")
            elif results.get((id(q), 0)) != target:
                errors.append(f"{q['id']}: açıq boşluq sualı — cavab hədəfi vermir ({results.get((id(q), 0))!r})")
        else:
            outp = results.get((id(q), None))
            want = q["options"][q["correctIndex"]] if q["type"] == "single" else q["answer"]
            if outp != want:
                errors.append(f"{q['id']}: çıxış {outp!r}, açar {want!r}")
            if q["type"] == "single" and sum(o == outp for o in q["options"]) != 1:
                errors.append(f"{q['id']}: çıxışa uyğun variant sayı 1 deyil")
    print(f"Kod sualları yenidən icra olundu: {len(jobs)} sual, {len(progs)} proqram")
    for e in [x for x in errors if 'təkrarlanır' not in x][:40] + [x for x in errors if 'təkrarlanır' in x][:10]:
        print("  XƏTA:", e)
    print("Xəta yoxdur." if not errors else f"{len(errors)} xəta")
    return 1 if errors else 0


def _join(q, out):
    """Çoxsətirli çıxış: sual «boşluqla ayrılıb» deyirsə sətirlər boşluqla birləşdirilir, əks halda bir sətir gözlənilir."""
    if out is None:
        return None
    lines = [l.rstrip() for l in out.rstrip().split("\n")]
    if len(lines) > 1 and "boşluqla ayrılıb" not in q["text"]:
        return None
    return " ".join(lines).strip()


def _excel_from_view(code):
    """Göstərilən cədvəldən xanaları və düsturu bərpa edir."""
    grid, formula = code.split("\n\nBoş xanaya yazılan düstur:\n")
    lines = grid.split("\n")
    cols = [c.strip() for c in lines[0].split("|")[1:]]
    cells = {}
    for l in lines[1:]:
        parts = [c.strip() for c in l.split("|")]
        row = parts[0]
        for c, v in zip(cols, parts[1:]):
            if v == "":
                continue
            if re.fullmatch(r"-?\d+", v):
                v = int(v)
            elif re.fullmatch(r"-?\d+\.\d+", v):
                v = float(v)
            cells[f"{c}{row}"] = v
    return dict(cells=cells, formula=formula)


def _sql_from_view(code):
    """Şərhdəki cədvəl görünüşündən CREATE/INSERT bərpa edir və sorğunu ayırır."""
    lines = code.split("\n")
    setup, query_lines, cur = [], [], None
    rows = []

    def flush():
        if cur:
            name, cols, data = cur
            types = []
            for k in range(len(cols)):
                vals = [d[k] for d in data if d[k] != "NULL"]
                types.append("INT" if vals and all(re.fullmatch(r"-?\d+", v) for v in vals) else "VARCHAR(30)")
            setup.append(f"CREATE TABLE {name} ({', '.join(f'{c} {t}' for c, t in zip(cols, types))});")
            if data:
                def v(x, t):
                    return "NULL" if x == "NULL" else (x if t == "INT" else "'" + x.replace("'", "''") + "'")
                setup.append(f"INSERT INTO {name} VALUES " + ", ".join("(" + ", ".join(v(x, t) for x, t in zip(d, types)) + ")" for d in data) + ";")
    i = 0
    while i < len(lines):
        l = lines[i]
        m = re.match(r"-- (\w+) cədvəli:$", l)
        m2 = re.match(r"-- (\w+) cədvəli \(x\): (.*)$", l)
        if m:
            flush()
            cols = [c.strip() for c in lines[i + 1][3:].split("|")]
            cur = (m.group(1), cols, [])
            i += 2
            while i < len(lines) and lines[i].startswith("-- ") and "cədvəli" not in lines[i]:
                cur[2].append([c.strip() for c in lines[i][3:].split("|")])
                i += 1
            continue
        if m2:
            flush()
            cur = (m2.group(1), ["x"], [[x.strip()] for x in m2.group(2).split(",")])
            i += 1
            continue
        if l.startswith("--") or not l.strip():
            i += 1
            continue
        query_lines.append(l)
        i += 1
    flush()
    q = "\n".join(query_lines)
    stmts = [s.strip() for s in q.split(";") if s.strip()]
    setup += [s + ";" for s in stmts[:-1]]
    if not any(s.startswith("CREATE") for s in setup):
        setup.insert(0, "CREATE TABLE dummy (x INT);")
    return "\n".join(setup), stmts[-1] + ";"


if __name__ == "__main__":
    sys.exit(main())
