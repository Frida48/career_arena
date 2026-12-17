"""Bacarıq testlərinin bankını yaradır: python3 gen.py [trek ...]"""
import importlib
import json
import os
import sys
import time

from skcore import build_track

OUT = os.path.join(os.path.dirname(__file__), "..", "..", "src", "data", "skills")
TRACKS = [("python", "Python", "t_python"), ("js", "JavaScript", "t_js"), ("java", "Java", "t_java"),
          ("cpp", "C++", "t_cpp"), ("csharp", "C#", "t_csharp"), ("sql", "SQL", "t_sql"),
          ("html", "HTML", "t_html"), ("css", "CSS", "t_css"), ("logic", "Məntiq", "t_logic"),
          ("analytic", "Analitik düşünmə", "t_analytic"),
          ("go", "Go", "t_go"), ("rust", "Rust", "t_rust"), ("php", "PHP", "t_php"), ("ts", "TypeScript", "t_ts"),
          ("dsa", "Verilənlər strukturu və alqoritmlər", "t_dsa"), ("oop", "Obyekt yönümlü proqramlaşdırma (OOP)", "t_oop"),
          ("git", "Git", "t_git"), ("linux", "Linux", "t_linux"), ("network", "Şəbəkələr", "t_network"),
          ("docker", "Docker", "t_docker"), ("excel", "Excel", "t_excel"), ("devops", "Cloud və DevOps", "t_devops")]


SEEDS = {1: 2026, 2: 2027}


def prior_keys(tid, set_no):
    """Əvvəlki dəstlərdəki bütün sualların (mətn, kod) açarları."""
    keys = set()
    for k in range(1, set_no):
        fn = os.path.join(OUT, f"{tid}.json" if k == 1 else f"{tid}-{k}.json")
        d = json.load(open(fn, encoding="utf-8"))
        for lv in d["levels"]:
            for quiz in lv["quizzes"]:
                for q in quiz:
                    keys.add((q["text"], q.get("code") or ""))
    return keys


# Bacarıq testləri iki bölməyə ayrılır: proqramlaşdırma dilləri və İT bacarıqları
LANGUAGES = ["python", "js", "ts", "java", "cpp", "csharp", "go", "rust", "php", "sql", "html", "css"]


def category(tid):
    return "languages" if tid in LANGUAGES else "it"


def main(only, set_no):
    os.makedirs(OUT, exist_ok=True)
    for tid, name, mod in TRACKS:
        if only and tid not in only:
            continue
        t0 = time.time()
        m = importlib.import_module(mod)
        levels = getattr(m, "LEVELS2", m.LEVELS) if set_no == 2 else m.LEVELS
        data = build_track(tid, name, levels, seed=SEEDS[set_no], used=prior_keys(tid, set_no), set_no=set_no)
        data = {k2: v for k, v in data.items() for k2, v in ([(k, v), ("category", category(tid))] if k == "name" else [(k, v)])}
        fn = f"{tid}.json" if set_no == 1 else f"{tid}-{set_no}.json"
        with open(os.path.join(OUT, fn), "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
        n = sum(len(q) for lv in data["levels"] for q in lv["quizzes"])
        print(f"{name}: {n} sual ({time.time() - t0:.0f} san)")


if __name__ == "__main__":
    args = sys.argv[1:]
    set_no = 1
    if args and args[0].startswith("--set="):
        set_no = int(args[0].split("=")[1])
        args = args[1:]
    main(args, set_no)
