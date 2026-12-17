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
