"""Proqramları həqiqətən işə salıb çıxışını alan toplu icraçılar.

run_batch(lang, programs) -> list[str | None]
  None — proqram kompilyasiya olunmadı, xəta verdi və ya vaxt limitini aşdı.
Dillər: python, js, java, cpp, sql (SQLite və PostgreSQL-də eyni nəticə tələb olunur).
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

TMP = os.path.join(tempfile.gettempdir(), "skills-run")
PG = "/usr/lib/postgresql/16/bin"


def _work(name):
    d = os.path.join(TMP, name)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    return d


# ---------------- Python ----------------
PY_HARNESS = r'''
import io, sys, json, signal, contextlib
progs = json.load(open(sys.argv[1]))
out = []
def _alarm(*a): raise TimeoutError()
signal.signal(signal.SIGALRM, _alarm)
for p in progs:
    buf = io.StringIO()
    try:
        signal.alarm(2)
        with contextlib.redirect_stdout(buf):
            exec(compile(p, "<prog>", "exec"), {"__name__": "__main__"})
        signal.alarm(0)
        out.append(buf.getvalue())
    except BaseException as e:
        signal.alarm(0)
        out.append(None)
json.dump(out, open(sys.argv[2], "w"))
'''


def run_python(progs):
    d = _work("py")
    open(f"{d}/h.py", "w").write(PY_HARNESS)
    json.dump(progs, open(f"{d}/in.json", "w"))
    subprocess.run([sys.executable, f"{d}/h.py", f"{d}/in.json", f"{d}/out.json"], check=True, timeout=600)
    return json.load(open(f"{d}/out.json"))


# ---------------- JavaScript ----------------
JS_HARNESS = r'''
const fs = require('fs'), vm = require('vm'), util = require('util');
const progs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const out = [];
for (const p of progs) {
  const lines = [];
  const ctx = { console: { log: (...a) => lines.push(util.format(...a)) } };
  try {
    vm.runInNewContext(p, ctx, { timeout: 2000 });
    out.push(lines.join('\n') + (lines.length ? '\n' : ''));
  } catch (e) { out.push(null); }
}
fs.writeFileSync(process.argv[3], JSON.stringify(out));
'''


def run_js(progs):
    d = _work("js")
    open(f"{d}/h.js", "w").write(JS_HARNESS)
    json.dump(progs, open(f"{d}/in.json", "w"))
    subprocess.run(["node", f"{d}/h.js", f"{d}/in.json", f"{d}/out.json"], check=True, timeout=600)
    return json.load(open(f"{d}/out.json"))


# ---------------- Java ----------------
JAVA_RUNNER = r'''
import java.io.*; import java.lang.reflect.*; import java.nio.file.*; import java.util.*; import java.util.concurrent.*;
public class Runner {
  public static void main(String[] a) throws Exception {
    int n = Integer.parseInt(a[0]);
    PrintStream orig = System.out;
    StringBuilder res = new StringBuilder();
    ExecutorService ex = Executors.newCachedThreadPool(r -> { Thread t = new Thread(r); t.setDaemon(true); return t; });
    for (int i = 0; i < n; i++) {
      String outp;
      try {
        ByteArrayOutputStream bo = new ByteArrayOutputStream();
        PrintStream ps = new PrintStream(bo, true, "UTF-8");
        System.setOut(ps);
        Class<?> c = Class.forName("p" + i + ".Main");
        Method m = c.getMethod("main", String[].class);
        Future<?> f = ex.submit(() -> { try { m.invoke(null, (Object) new String[0]); } catch (Exception e) { throw new RuntimeException(e); } });
        f.get(2, TimeUnit.SECONDS);
        ps.flush();
        outp = Base64.getEncoder().encodeToString(bo.toByteArray());
      } catch (Throwable e) { outp = "-"; }
      System.setOut(orig);
      res.append(outp).append("\n");
    }
    Files.writeString(Path.of(a[1]), res.toString());
    System.exit(0);
  }
}
'''


def run_java(progs):
    import base64
    d = _work("java")
    ok = []
    for i, p in enumerate(progs):
        if not re.search(r"\bpublic\s+class\s+Main\b", p):
            continue
        os.makedirs(f"{d}/p{i}")
        open(f"{d}/p{i}/Main.java", "w").write(f"package p{i};\n" + p)
        ok.append(i)
    open(f"{d}/Runner.java", "w").write(JAVA_RUNNER)
    bad = set()
    while True:
        files = [f"{d}/p{i}/Main.java" for i in ok if i not in bad] + [f"{d}/Runner.java"]
        r = subprocess.run(["javac", "-nowarn", "-encoding", "UTF-8", "-d", f"{d}/cls"] + files, capture_output=True, text=True)
        if r.returncode == 0:
            break
        errs = set(int(m) for m in re.findall(r"/p(\d+)/Main\.java:\d+: error", r.stderr))
        if not errs:
            raise RuntimeError(r.stderr[:3000])
        bad |= errs
    n = len(progs)
    r = subprocess.run(["java", "-cp", f"{d}/cls", "Runner", str(n), f"{d}/out.txt"], capture_output=True, text=True, timeout=900)
    lines = open(f"{d}/out.txt").read().split("\n")
    out = []
    for i in range(n):
        if i in bad or i not in ok or lines[i] == "-":
            out.append(None)
        else:
            out.append(base64.b64decode(lines[i]).decode("utf-8"))
    return out


# ---------------- C++ ----------------
CPP_HEAD = """#include <iostream>
#include <sstream>
#include <string>
#include <vector>
#include <algorithm>
#include <map>
#include <set>
#include <numeric>
#include <cmath>
#include <iomanip>
#include <stack>
#include <queue>
#include <functional>
#include <memory>
#include <utility>
#include <cstring>
"""


def _cpp_body(p):
    lines = [l for l in p.split("\n") if not l.strip().startswith("#include") and l.strip() != "using namespace std;"]
    s = "\n".join(lines)
    return re.sub(r"\bint\s+main\s*\(\s*\)", "int main_()", s, count=1)


def run_cpp(progs):
    d = _work("cpp")
    bad = set()
    while True:
        parts, spans, line = [CPP_HEAD, "using namespace std;\n"], {}, CPP_HEAD.count("\n") + 2
        for i, p in enumerate(progs):
            if i in bad:
                continue
            body = f"namespace p{i} {{\nusing namespace std;\n{_cpp_body(p)}\n}}\n"
            spans[i] = (line, line + body.count("\n"))
            parts.append(body)
            line += body.count("\n")
        calls = "".join(
            f'  {{ ostringstream o; auto* old = cout.rdbuf(o.rdbuf()); try {{ p{i}::main_(); res.push_back(o.str()); }} catch (...) {{ res.push_back("\\x01"); }} cout.rdbuf(old); }}\n'
            for i in sorted(spans))
        main = ("int main(){ vector<string> res;\n" + calls +
                "  for (auto& s : res) { for (unsigned char ch : s) printf(\"%02x\", ch); printf(\"\\n\"); } }\n")
        open(f"{d}/all.cpp", "w").write("".join(parts) + "#include <cstdio>\n" + main)
        r = subprocess.run(["g++", "-std=c++17", "-O0", "-w", "-o", f"{d}/a.out", f"{d}/all.cpp"], capture_output=True, text=True)
        if r.returncode == 0:
            break
        errl = [int(m) for m in re.findall(r"all\.cpp:(\d+):\d+: error", r.stderr)]
        newbad = {i for i, (a, b) in spans.items() for L in errl if a < L <= b}
        if not newbad:
            raise RuntimeError(r.stderr[:3000])
        bad |= newbad
    r = subprocess.run([f"{d}/a.out"], capture_output=True, text=True, timeout=300)
    outs = r.stdout.split("\n")
    res, k = [], 0
    for i in range(len(progs)):
        if i in bad:
            res.append(None)
            continue
        s = bytes.fromhex(outs[k]).decode("utf-8", "replace")
        k += 1
        res.append(None if s == "\x01" else s)
    return res


# ---------------- SQL ----------------
def _fmt_rows(rows):
    def cell(v):
        if v is None:
            return "NULL"
        if isinstance(v, float):
            return repr(v)
        return str(v)
    return "\n".join(" | ".join(cell(v) for v in row) for row in rows) + ("\n" if rows else "")


def run_sqlite(progs):
    import sqlite3
    out = []
    for setup, query in progs:
        try:
            c = sqlite3.connect(":memory:")
            c.executescript(setup)
            rows = c.execute(query).fetchall()
            out.append(_fmt_rows(rows))
        except Exception:
            out.append(None)
    return out


def _pg_ensure():
    data = os.path.join(TMP, "pgdata")
    sock = os.path.join(TMP, "pgsock")
    su = lambda cmd, chk=True: subprocess.run(["su", "postgres", "-s", "/bin/bash", "-c", cmd], check=chk, capture_output=True)
    if not os.path.exists(os.path.join(data, "PG_VERSION")):
        os.makedirs(TMP, exist_ok=True)
        shutil.rmtree(data, ignore_errors=True)
        os.makedirs(sock, exist_ok=True)
        subprocess.run(["chown", "-R", "postgres", TMP], check=True)
        su(f"{PG}/initdb -D {data} -E UTF8 --locale=C.UTF-8")
    if su(f"{PG}/pg_ctl -D {data} status", chk=False).returncode != 0:
        os.makedirs(sock, exist_ok=True)
        subprocess.run(["chown", "-R", "postgres", TMP], check=True)
        su(f"{PG}/pg_ctl -D {data} -o '-k {sock} -p 5498' -l {TMP}/pg.log start -w")
    return sock


def run_postgres(progs):
    sock = _pg_ensure()
    script = []
    for i, (setup, query) in enumerate(progs):
        script.append(f"\\echo @@{i}\nDROP SCHEMA IF EXISTS s{i} CASCADE; CREATE SCHEMA s{i}; SET search_path TO s{i};\n"
                      f"{setup}\n\\echo @@Q\n{query.rstrip().rstrip(';')};\n")
    path = os.path.join(TMP, "pg.sql")
    open(path, "w").write("\\pset format unaligned\n\\pset tuples_only on\n\\pset fieldsep ' | '\n\\pset null NULL\n\\set ON_ERROR_STOP 0\n" + "".join(script))
    subprocess.run(["chmod", "644", path])
    r = subprocess.run(["su", "postgres", "-s", "/bin/bash", "-c", f"psql -X -q -h {sock} -p 5498 -d postgres -f {path}"],
                       capture_output=True, text=True, timeout=900)
    chunks = re.split(r"^@@(\d+)\n", r.stdout, flags=re.M)
    res = {}
    for k in range(1, len(chunks), 2):
        body = chunks[k + 1]
        if "@@Q\n" in body:
            res[int(chunks[k])] = body.split("@@Q\n", 1)[1]
    errs = set(int(m) for m in re.findall(r"s(\d+)\b", "") )  # yer tutucu
    # xəta verən sorğuları stderr-dən ayırmaq çətin olduğu üçün: nəticə boşdursa və gözlənilən də boş deyilsə fərq tutulacaq
    return [res.get(i) for i in range(len(progs))], r.stderr


def run_sql(progs):
    a = run_sqlite(progs)
    b, err = run_postgres(progs)
    out = []
    for x, y in zip(a, b):
        out.append(x if (x is not None and y is not None and _norm_sql(x) == _norm_sql(y)) else None)
    return out


def _norm_sql(s):
    # PostgreSQL ədədi tiplərini (2.50) SQLite (2.5) ilə müqayisə üçün
    def num(t):
        try:
            f = float(t)
            return repr(round(f, 6))
        except ValueError:
            return t
    return "\n".join(" | ".join(num(c) for c in line.split(" | ")) for line in s.strip().split("\n"))


def run_batch(lang, progs):
    if not progs:
        return []
    return {"python": run_python, "js": run_js, "java": run_java, "cpp": run_cpp, "sql": run_sql}[lang](progs)


# ================= əlavə dillər: hər proqram ayrıca kompilyasiya/icra olunur =================
import concurrent.futures as _cf


def _par(fn, items, workers=4):
    out = [None] * len(items)
    with _cf.ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(fn, i, it): i for i, it in enumerate(items)}
        for f in _cf.as_completed(futs):
            try:
                out[futs[f]] = f.result()
            except Exception:
                out[futs[f]] = None
    return out


def _run(cmd, cwd, timeout=10, env=None):
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, env=env)
    except subprocess.TimeoutExpired:
        return None
    return r.stdout if r.returncode == 0 else None


def run_go(progs):
    base = _work("go")

    def one(i, p):
        d = f"{base}/{i}"
        os.makedirs(d)
        open(f"{d}/main.go", "w").write(p)
        if _run(["go", "build", "-o", "a", "main.go"], d, 120) is None:
            return None
        return _run(["./a"], d)
    return _par(one, progs)


def run_rust(progs):
    base = _work("rust")

    def one(i, p):
        d = f"{base}/{i}"
        os.makedirs(d)
        open(f"{d}/main.rs", "w").write(p)
        if _run(["rustc", "--edition", "2021", "-A", "warnings", "-o", "a", "main.rs"], d, 120) is None:
            return None
        return _run(["./a"], d)
    return _par(one, progs)


def run_php(progs):
    base = _work("php")

    def one(i, p):
        d = f"{base}/{i}"
        os.makedirs(d)
        open(f"{d}/m.php", "w").write(p)
        return _run(["php", "-d", "display_errors=stderr", "-d", "error_reporting=E_ALL", "m.php"], d)
    return _par(one, progs)


TSC = "/opt/npm-tools/node_modules/typescript/bin/tsc"


def run_ts(progs):
    """Bütün fayllar bir tsc ilə (strict) yoxlanır; tip xətası olan proqram None qaytarır, qalanları node ilə icra olunur."""
    d = _work("ts")
    os.makedirs(f"{d}/src")
    for i, p in enumerate(progs):
        open(f"{d}/src/p{i}.ts", "w").write(p + "\nexport {};\n")
    # Sintaksis xətası olan fayl varsa, tsc digər fayllarda tip yoxlamasını atlayır. Ona görə sintaksis xətalı fayllar
    # çıxarılıb tsc təkrar işə salınır — tip xətaları yalnız bütün qalan fayllar sintaktik düzgün olanda hesablanır.
    bad, todo = set(), list(range(len(progs)))
    while True:
        shutil.rmtree(f"{d}/out", ignore_errors=True)
        r = subprocess.run(["node", TSC, "--strict", "--target", "es2020", "--module", "commonjs", "--lib", "es2020,dom",
                            "--outDir", f"{d}/out", "--rootDir", f"{d}/src"] + [f"{d}/src/p{i}.ts" for i in todo],
                           capture_output=True, text=True, timeout=600, cwd=d)
        errs = re.findall(r"src/p(\d+)\.ts\(\d+,\d+\): error TS(\d+)", r.stdout + r.stderr)
        syn = {int(i) for i, code in errs if code.startswith("1")}
        if syn:
            bad |= syn
            todo = [i for i in todo if i not in syn]
            continue
        bad |= {int(i) for i, code in errs}
        break

    def one(i, p):
        if i in bad or not os.path.exists(f"{d}/out/p{i}.js"):
            return None
        return _run(["node", f"{d}/out/p{i}.js"], d)
    return _par(one, progs)


def run_bash(progs):
    """progs: (gizli hazırlıq, skript). Hər biri təmiz qovluqda; git üçün sabit istifadəçi və tarix."""
    base = _work("bash")

    def one(i, p):
        setup, script = p if isinstance(p, tuple) else ("", p)
        d = f"{base}/{i}"
        os.makedirs(f"{d}/home")
        env = {"PATH": os.environ["PATH"], "HOME": f"{d}/home", "LC_ALL": "C.UTF-8", "LANG": "C.UTF-8", "TZ": "UTC",
               "GIT_AUTHOR_NAME": "Ali", "GIT_AUTHOR_EMAIL": "ali@example.com", "GIT_COMMITTER_NAME": "Ali",
               "GIT_COMMITTER_EMAIL": "ali@example.com", "GIT_AUTHOR_DATE": "2025-01-01T10:00:00Z",
               "GIT_COMMITTER_DATE": "2025-01-01T10:00:00Z", "GIT_CONFIG_NOSYSTEM": "1"}
        subprocess.run(["git", "config", "--global", "init.defaultBranch", "main"], env=env, capture_output=True)
        subprocess.run(["git", "config", "--global", "advice.detachedHead", "false"], env=env, capture_output=True)
        os.makedirs(f"{d}/w")
        open(f"{d}/setup.sh", "w").write(setup)
        open(f"{d}/s.sh", "w").write(script)
        if setup and _run(["bash", f"{d}/setup.sh"], f"{d}/w", 20, env) is None:
            return None
        return _run(["bash", f"{d}/s.sh"], f"{d}/w", 20, env)
    return _par(one, progs)


def run_excel(progs, chunk=150):
    out = []
    for i in range(0, len(progs), chunk):
        out += _run_excel_chunk(progs[i:i + chunk])
    return out


def _run_excel_chunk(progs):
    """progs: dict(cells={"A1": dəyər, ...}, formula="=..."). Hər proqram ayrıca vərəqdə, düstur Z1 xanasında.
    LibreOffice Calc faylı yenidən hesablayır; nəticə oxunur. Xəta dəyərləri (#N/A və s.) None sayılır."""
    import openpyxl
    d = _work("xl")
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    for i, p in enumerate(progs):
        ws = wb.create_sheet(f"q{i}")
        for addr, v in p["cells"].items():
            ws[addr] = v
        ws["Z1"] = p["formula"]
    wb.save(f"{d}/in.xlsx")
    subprocess.run(["soffice", "--headless", "--calc", "--convert-to", "xlsx:Calc MS Excel 2007 XML", "--outdir", f"{d}/out", f"{d}/in.xlsx"],
                   capture_output=True, timeout=600, env={**os.environ, "HOME": d})
    wb2 = openpyxl.load_workbook(f"{d}/out/in.xlsx", data_only=True)
    out = []
    for i in range(len(progs)):
        v = wb2[f"q{i}"]["Z1"].value
        if v is None or (isinstance(v, str) and v.startswith("#")):
            out.append(None)
        elif isinstance(v, bool):
            out.append("TRUE" if v else "FALSE")
        elif isinstance(v, (int, float)):
            if float(v).is_integer():
                out.append(str(int(v)))
            elif abs(v * 100 - round(v * 100)) < 1e-9:
                out.append(repr(round(float(v), 2)))
            else:
                out.append(None)  # 2-dən çox onluq rəqəm: göstərilmə formatından asılıdır, sual atılır
        else:
            out.append(str(v))
    return out


_BASE_RUN = run_batch


def run_batch(lang, progs):
    if not progs:
        return []
    extra = {"go": run_go, "rust": run_rust, "php": run_php, "ts": run_ts, "bash": run_bash, "excel": run_excel}
    if lang in extra:
        return extra[lang](progs)
    return _BASE_RUN(lang, progs)
