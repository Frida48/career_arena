"""Bacarıq testləri: 3 səviyyə × 5 quiz × 20 sual.
Başlanğıc və orta: hər quizdə 15 qapalı (5 variant) + 5 açıq; irəli: 10 qapalı + 10 açıq.

Şablon (template) — f(r) funksiyası, aşağıdakı spesifikasiyalardan birini qaytarır:
  {"kind": "out", "lang", "code", ["run"], ["muts"], ["extra"], ["ask"], ["why"]}
      Proqramın çıxışı soruşulur. Cavab proqramı həqiqətən işə salmaqla alınır.
      Qapalı sualda səhv variantlar: dəyişdirilmiş proqramların (muts) real çıxışları + extra + rəqəm yaxınları;
      cavabdan fərqli istənilən sətir səhvdir, çünki proqram yalnız bir çıxış verir.
  {"kind": "fill", "lang", "code" (içində ___), "cands": [düzgün, səhv...], ["space"], ["ask"], ["why"]}
      Boşluq doldurma. Hədəf çıxış düzgün variantla işə salınaraq alınır; qapalı sualda
      5 variantın hamısı işə salınır və yalnız biri hədəf çıxışı verməlidir. Açıq sualda isə
      "space" siyahısındakı bütün alternativlər yoxlanır — heç biri hədəf çıxışı verməməlidir.
  {"kind": "mcq", "t", ["code"], "a", "d": [...]}      — bilik sualı (əl ilə yoxlanmış)
  {"kind": "open", "t", ["code"], "ans"}               — açıq bilik/hesab sualı
"""
import random
import re

from runners import run_batch

LEVELS = [("beginner", "Başlanğıc"), ("intermediate", "Orta"), ("advanced", "İrəli")]
SPLIT = {"beginner": (15, 5), "intermediate": (15, 5), "advanced": (10, 10)}
QUIZZES = 5
LANG_NAME = {"python": "Python", "js": "JavaScript", "java": "Java", "cpp": "C++", "sql": "SQL", "cs": "C#", "go": "Go", "rust": "Rust", "php": "PHP", "ts": "TypeScript", "bash": "Bash"}


class Bad(Exception):
    """Şablon bu təsadüfi parametrlərlə yararsız sual verdi — atılır."""


def _one_line(s):
    if s is None:
        return None
    s = s.rstrip("\n").rstrip()
    if "\n" in s or s == "" or len(s) > 60 or s != s.lstrip() or "  " in s or s in ("inf", "-inf", "nan"):
        return None
    return s


def _num_near(a):
    out = []
    nums = list(re.finditer(r"-?\d+", a))
    if len(nums) > 1 or (nums and nums[0].group() != a):
        for delta in (1, -1, 2, -2):
            for m in nums:
                v = int(m.group()) + delta
                out.append(a[:m.start()] + str(v) + a[m.end():])
        return out
    try:
        v = int(a)
        out = [str(v + 1), str(v - 1), str(v + 2), str(v - 2), str(v * 2), str(-v), str(v + 10)]
    except ValueError:
        try:
            v = float(a)
            out = [str(round(v + 1, 4)), str(round(v - 1, 4)), str(round(v * 2, 4)), str(int(v)) if v != int(v) else str(v) + "0"]
        except (ValueError, OverflowError):
            pass
    return out


def _realize(specs, track):
    """Kod işə salınır, suallar qurulur. Yararsızlar atılır."""
    jobs = {}  # lang -> list of programs

    def add(lang, prog):
        jobs.setdefault(lang, []).append(prog)
        return (lang, len(jobs[lang]) - 1)

    plan = []
    for sp, closed, tid in specs:
        k = sp["kind"]
        if k == "out":
            lang = sp.get("runlang", sp["lang"])
            main = add(lang, sp.get("run", sp["code"]))
            muts = [add(lang, m) for m in sp.get("muts", [])]
            plan.append((sp, closed, tid, main, muts))
        elif k == "fill":
            lang = sp.get("runlang", sp["lang"])
            tpl = sp.get("run", sp["code"])
            cands = sp["cands"] if closed else [sp["cands"][0]] + list(sp.get("space", []))
            if isinstance(tpl, tuple):
                sub = lambda c, tpl=tpl: (tpl[0], tpl[1].replace("___", c))
            elif isinstance(tpl, dict):
                sub = lambda c, tpl=tpl: {**tpl, "formula": tpl["formula"].replace("___", c)}
            else:
                sub = lambda c, tpl=tpl: tpl.replace("___", c)
            refs = [add(lang, sub(c)) for c in cands]
            plan.append((sp, closed, tid, refs, cands))
        else:
            plan.append((sp, closed, tid, None, None))
    res = {lang: run_batch(lang, progs) for lang, progs in jobs.items()}
    raw = lambda ref: res[ref[0]][ref[1]]

    out = []
    for sp, closed, tid, a, b in plan:
        k = sp["kind"]

        def get(ref, sp=sp):
            v = raw(ref)
            if v is not None and sp.get("join"):
                v = sp["join"].join(v.rstrip("\n").split("\n"))
            return v

        q = dict(tid=tid, code=sp.get("code"), lang=sp.get("lang"))
        if k == "out":
            ans = _one_line(get(a))
            if ans is None:
                continue
            q["code"] = sp["code"]
            q["t"] = sp.get("ask", "Proqram icra olunduqda ekranda nə çap olunacaq?")
            q["why"] = sp.get("why", "")
            if closed:
                pool = []
                for m in b:
                    v = _one_line(get(m))
                    if v is not None and v != ans and v not in pool:
                        pool.append(v)
                for v in sp.get("extra", []) + _num_near(ans):
                    v = str(v)
                    if v != ans and v not in pool and "\n" not in v:
                        pool.append(v)
                if len(pool) < 4:
                    continue
                q.update(type="single", a=ans, d=pool[:4])
            else:
                if len(ans) > 24 or " | " in ans or "; " in ans or "," in ans:
                    continue
                q.update(type="open", ans=ans)
        elif k == "fill":
            outs = [get(x) for x in a]
            target = _one_line(outs[0])
            if target is None:
                continue
            if any(_one_line(o) == target for o in outs[1:]):
                continue  # başqa variant da eyni nəticəni verir — sual birmənalı deyil
            q["code"] = sp["code"]
            q["t"] = sp.get("ask", "Proqramın çıxışı «{out}» olması üçün ___ yerinə nə yazılmalıdır?").replace("{out}", target)
            q["why"] = sp.get("why", "")
            if closed:
                q.update(type="single", a=b[0], d=b[1:5])
                if len(set(b[:5])) != 5:
                    continue
            else:
                q.update(type="open", ans=b[0])
        elif k == "mcq":
            q.update(type="single", t=sp["t"], code=sp.get("code"), a=sp["a"], d=list(sp["d"]), why=sp.get("why", ""))
        else:
            q.update(type="open", t=sp["t"], code=sp.get("code"), ans=sp["ans"], why=sp.get("why", ""))
        out.append(q)
    return out


def _key(q):
    # eyni mətn + kod bir dəfədən çox (nə qapalı, nə açıq kimi) işlənmir
    return (q["t"], q.get("code") or "")


def build_level(track, level, closed_tpls, open_tpls, seed, used, per_tpl=None):
    """closed_tpls/open_tpls: [(ad, f)]; hər şablondan kifayət qədər sual yaradılır."""
    n_closed, n_open = (x * QUIZZES for x in SPLIT[level])
    r = random.Random(f"{seed}-{track}-{level}")
    specs = []
    for closed, tpls, need in ((True, closed_tpls, n_closed), (False, open_tpls, n_open)):
        if not tpls:
            raise RuntimeError(f"{track}/{level}: şablon yoxdur")
        want = per_tpl or max(10, -(-need * 6 // len({t for t, _ in tpls})))
        for tid, f in tpls:
            made, tries = 0, 0
            lim = 1 if getattr(f, "once", False) else want
            while made < lim and tries < lim * 12:
                tries += 1
                try:
                    sp = f(r)
                except Bad:
                    continue
                if sp is None:
                    continue
                specs.append((sp, closed, tid))
                made += 1
    qs = _realize(specs, track)
    chosen = {True: {}, False: {}}
    for q in qs:
        k = _key(q)
        if k in used:
            continue
        used.add(k)
        chosen[q["type"] == "single"].setdefault(q["tid"], []).append(q)
    pick = {}
    for closed, need in ((True, n_closed), (False, n_open)):
        groups = [chosen[closed][k] for k in sorted(chosen[closed])]
        for g in groups:
            r.shuffle(g)
        sel = []
        while len(sel) < need and any(groups):
            for g in groups:
                if g and len(sel) < need:
                    sel.append(g.pop())
        if len(sel) < need:
            stat = {k: len(v) for k, v in chosen[closed].items()}
            gen = {}
            for sp, c, tid in specs:
                if c == closed:
                    gen[tid] = gen.get(tid, 0) + 1
            print("  yaradılan:", gen, "\n  qalan:", {k: sum(1 for q in qs if q["tid"] == k and (q["type"] == "single") == closed) for k in gen})
            raise RuntimeError(f"{track}/{level}: {'qapalı' if closed else 'açıq'} sual çatmır: {len(sel)}/{need}")
        pick[closed] = sel
    nc, no = SPLIT[level]
    quizzes = []
    for qi in range(QUIZZES):
        items = pick[True][qi::QUIZZES][:nc] + pick[False][qi::QUIZZES][:no]
        assert len(items) == nc + no
        r.shuffle(items)
        quizzes.append([_final(track, level, qi, k, q, r) for k, q in enumerate(items)])
    return quizzes


ID_TAG = ""


def _final(track, level, qi, k, q, r):
    out = dict(id=f"{track}{ID_TAG}-{level[0]}-q{qi + 1}-{k + 1:02d}", level=level, type=q["type"], text=q["t"])
    if q.get("code"):
        out["code"] = q["code"]
        out["lang"] = q.get("lang")
    if q["type"] == "single":
        opts = [q["a"]] + list(q["d"])[:4]
        assert len(opts) == 5 and len(set(opts)) == 5, (q["t"], opts)
        r.shuffle(opts)
        out["options"] = opts
        out["correctIndex"] = opts.index(q["a"])
        ans = q["a"]
    else:
        out["answer"] = q["ans"]
        ans = q["ans"]
    why = q.get("why") or ""
    out["explanation"] = (why + (" " if why else "") + f"Düzgün cavab: {ans}").strip()
    return out


def build_track(track, name, levels, seed=2026, used=None, set_no=1):
    """levels: {"beginner": (closed_tpls, open_tpls), ...}
    used — əvvəlki dəstlərin sualları (mətn, kod): onlar təkrar seçilmir."""
    global ID_TAG
    ID_TAG = "" if set_no == 1 else f"-{set_no}"
    used = set() if used is None else used
    data = dict(track=track, name=name, set=set_no, levels=[])
    for lv, lname in LEVELS:
        c, o = levels[lv]
        data["levels"].append(dict(level=lv, name=lname, quizzes=build_level(track, lv, c, o, seed, used)))
    return data


# ---------- köməkçilər ----------
def _once(f):
    f.once = True
    return f


def mcqs(items, tid="mcq", lang=None):
    """[(sual, düzgün, [səhvlər], kod|None)] -> şablonlar. Hamısı bir qrupdur (tid): seçimdə bir şablon kimi sayılır."""
    out = []
    for it in items:
        t, a, d = it[0], it[1], it[2]
        code = it[3] if len(it) > 3 else None
        assert len(d) >= 4 and a not in d and len(set(d)) == len(d), (t, a, d)
        out.append((tid, _once(lambda r, t=t, a=a, d=d, code=code: dict(kind="mcq", t=t, a=a, d=r.sample(d, 4), code=code, lang=lang))))
    return out


def opens(items, tid="open", lang=None):
    out = []
    for it in items:
        t, ans = it[0], it[1]
        code = it[2] if len(it) > 2 else None
        out.append((tid, _once(lambda r, t=t, ans=ans, code=code: dict(kind="open", t=t, ans=ans, code=code, lang=lang))))
    return out
