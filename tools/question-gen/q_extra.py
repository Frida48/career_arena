"""Əlavə quiz: hər sinif × hər mövzu üçün 1 yeni quiz (Quiz 4).

- Riyaziyyat: 20 sual, Azərbaycan və İngilis dili: 30 sual; Reading: hər sinif üçün 1 yeni mətn × 8 sual (Quiz 11).
- Mövcud generatorlar və şablonlar yeni seed ilə işə salınır. Əvvəlki BÜTÜN suallar (bütün siniflər, bütün quizlər)
  istisna olunur:
    riyaziyyat — eyni mətn bir daha işlənmir;
    Azərbaycan / İngilis dili — eyni şərt + eyni variantlar və ya eyni şərt + eyni düzgün cavab bir daha işlənmir.
- Yoxlamalar əsas generatorlardakı kimidir: riyaziyyatda hər cavab müstəqil üsulla (chk) yenidən hesablanır,
  dil suallarında şərt 5 variantın hər birində yenidən yoxlanır və düz bir variant ödəməlidir.
- Mövcud quizlər dəyişmir; yeni quiz faylın sonuna əlavə olunur. Skript təkrar işə salınanda əvvəl əlavə quizi silir.

İşə salmaq:  python3 q_extra.py
"""
import functools
import json
import random

import azbuild
import mbuild
from quiz import OUT, build_fixed
import q_math
import q_az
import q_en
from en_read_extra import EXTRA
import az_extra

SEED = 2031
BASE = {"math": 3, "az": 3, "en": 3}  # əsas quizlərin sayı (Reading: 10)
BASE_READING = 10


def load(g, subj):
    return json.loads((OUT / f"grade{g}-{subj}.json").read_text(encoding="utf-8"))


def strip_extra(d):
    for t in d["topics"]:
        n = BASE_READING if t["topicId"] == "eng-reading" else BASE[d["subject"]]
        del t["quizzes"][n:]
    return d


def renum(quiz, g, tid, qi):
    for n, q in enumerate(quiz, 1):
        q["id"] = f"g{g}-{tid}-q{qi}-{n:02d}"
    return quiz


def one_quiz(builder_mod, build, g, tid, tpls, used):
    """Əsas qurucunu 1 quiz üçün işə salır."""
    old = builder_mod.QUIZZES, builder_mod.TOTAL
    builder_mod.QUIZZES, builder_mod.TOTAL = 1, builder_mod.PER_QUIZ
    try:
        return build(g, tid, tpls, SEED, used)[0]
    finally:
        builder_mod.QUIZZES, builder_mod.TOTAL = old


def lang_build(grade, topic_id, templates, used, need=azbuild.PER_QUIZ):
    """azbuild.build-in 1 quizlik variantı. Fərq: bir şablon yeni sual verə bilmirsə (bütün kombinasiyaları
    artıq işlənib), o, «tükənmiş» sayılır və quiz digər şablonlarla tamamlanır. Yoxlamalar eynidir (azbuild.check)."""
    r = random.Random(f"{SEED}-{grade}-{topic_id}")
    made, per, miss, dead = [], {}, {}, set()
    i = 0
    while len(made) < need:
        live = [k for k in range(len(templates)) if k not in dead]
        if not live:
            raise RuntimeError(f"{grade}/{topic_id}: unikal sual çatmır ({len(made)}); şablonlar: {per}")
        k = live[i % len(live)]
        i += 1
        low = min(per.get(j, 0) for j in live)
        if per.get(k, 0) > low:
            continue  # şablonlar bərabər paylansın
        q = templates[k](r, grade)
        if q is not None:
            azbuild.check(q, f"{grade}/{topic_id}/{templates[k].__name__}")
            key = (q["t"], tuple(sorted(q["opts"])))
            if key in used:
                q = None
        if q is None:
            miss[k] = miss.get(k, 0) + 1
            if miss[k] > 30000:
                dead.add(k)
            continue
        miss[k] = 0
        used.add(key)
        q["_tpl"] = templates[k].__name__
        per[k] = per.get(k, 0) + 1
        made.append(q)
    r.shuffle(made)
    out = []
    for n, q in enumerate(made, 1):
        diff = q.get("diff", "hard") if grade == 10 else "hard"
        item = {"id": f"g{grade}-{topic_id}-q1-{n:02d}", "difficulty": diff}
        if q.get("passage"):
            item["passage"] = q["passage"]
        item.update({"text": q["t"], "type": "single", "options": q["opts"], "correctIndex": q["ok"].index(True),
                     "explanation": q["e"]})
        out.append(item)
    return out


def guard_correct(tpls, seen):
    """Dil şablonlarını bürüyür: eyni şərt + eyni düzgün cavab olan sual bir daha çıxmasın."""
    out = []
    for f in tpls:
        @functools.wraps(f)
        def w(r, g, f=f):
            q = f(r, g)
            if q is None:
                return None
            ok = q["ok"]
            if sum(bool(x) for x in ok) != 1:
                return q  # azbuild.check xətanı göstərəcək
            k = (q["t"], q.get("passage"), q["opts"][ok.index(True)])
            if k in seen:
                return None
            # «Gördüyünüz kimi» ara sözdür, amma tərkibində feili sifət forması var — feil/feili sifət şərtli
            # suallarda mübahisə yaratmasın deyə belə suallar atılır
            if "feil" in q["t"] and any("Gördüyünüz kimi" in o for o in q["opts"]):
                return None
            seen.add(k)
            return q
        out.append(w)
    return out


def main():
    az_extra.install(q_az.ALL)
    data = {(g, s): strip_extra(load(g, s)) for g in (9, 10, 11) for s in ("math", "az", "en")}

    # ---- əvvəlki suallar ----
    math_used = {q["text"] for (g, s), d in data.items() if s == "math"
                 for t in d["topics"] for qz in t["quizzes"] for q in qz}
    lang_used = {s: set() for s in ("az", "en")}
    lang_correct = {s: set() for s in ("az", "en")}
    for (g, s), d in data.items():
        if s == "math":
            continue
        for t in d["topics"]:
            for qz in t["quizzes"]:
                for q in qz:
                    if q["type"] != "single":
                        continue
                    lang_used[s].add((q["text"], tuple(sorted(q["options"]))))
                    lang_correct[s].add((q["text"], q.get("passage"), q["options"][q["correctIndex"]]))

    for g in (9, 10, 11):
        # Riyaziyyat
        d = data[(g, "math")]
        for t in d["topics"]:
            tid = t["topicId"]
            qz = one_quiz(mbuild, mbuild.build, g, tid, q_math.ALL[tid][g], math_used)
            t["quizzes"].append(renum(qz, g, tid, len(t["quizzes"]) + 1))
        # Azərbaycan dili
        d = data[(g, "az")]
        for t in d["topics"]:
            tid = t["topicId"]
            tpls = guard_correct(q_az.ALL[tid][g], lang_correct["az"])
            qz = lang_build(g, tid, tpls, lang_used["az"])
            t["quizzes"].append(renum(qz, g, tid, len(t["quizzes"]) + 1))
        # İngilis dili
        d = data[(g, "en")]
        for t in d["topics"]:
            tid = t["topicId"]
            if tid == "eng-reading":
                p = EXTRA[g]
                text = f"{p['title']}\n\n{p['text']}"
                items = [dict(t=q, a=a, d=dd, passage=text, diff="medium" if (g == 10 and k < 3) else "hard",
                              e=f"Cavab mətnə əsaslanır: «{a}».") for k, (q, a, dd) in enumerate(p["qs"])]
                qz = build_fixed(g, tid, [items], seed=SEED)[0]
            else:
                tpls = guard_correct(q_en.ALL[tid][g], lang_correct["en"])
                qz = lang_build(g, tid, tpls, lang_used["en"])
            t["quizzes"].append(renum(qz, g, tid, len(t["quizzes"]) + 1))

    for (g, s), d in data.items():
        (OUT / f"grade{g}-{s}.json").write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        n = sum(len(t["quizzes"][-1]) for t in d["topics"])
        print(f"grade{g}-{s}.json: {len(d['topics'])} mövzu, +{n} yeni sual")


if __name__ == "__main__":
    main()
