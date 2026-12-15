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
          ("analytic", "Analitik düşünmə", "t_analytic")]


def main(only):
    os.makedirs(OUT, exist_ok=True)
    for tid, name, mod in TRACKS:
        if only and tid not in only:
            continue
        t0 = time.time()
        m = importlib.import_module(mod)
        data = build_track(tid, name, m.LEVELS)
        with open(os.path.join(OUT, f"{tid}.json"), "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
        n = sum(len(q) for lv in data["levels"] for q in lv["quizzes"])
        print(f"{name}: {n} sual ({time.time() - t0:.0f} san)")


if __name__ == "__main__":
    main(sys.argv[1:])
