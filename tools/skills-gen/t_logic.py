"""Məntiq: hər sualın cavabı proqramla hesablanır və ya tam yoxlanır:
ardıcıllıqlar (qayda ilə), doğruluq cədvəlləri, ekvivalentlik (bütün dəyər dəstləri yoxlanır), cəngavər və yalançılar
(bütün variantlar yoxlanır, yalnız tək həlli olanlar saxlanır), sıralama tapmacaları (bütün permutasiyalar), sillogizmlər
(Venn modelləri ilə yoxlanır), həftə günləri, Dirixle prinsipi."""
import itertools

from skcore import Bad, mcqs

L = "logic"
PEOPLE = ["Anar", "Bahar", "Cavid", "Dilarə", "Emil", "Fidan", "Günel", "Həsən"]
DAYS = ["bazar ertəsi", "çərşənbə axşamı", "çərşənbə", "cümə axşamı", "cümə", "şənbə", "bazar"]
DAYS_COP = ["bazar ertəsidir", "çərşənbə axşamıdır", "çərşənbədir", "cümə axşamıdır", "cümədir", "şənbədir", "bazardır"]


def _abl(name):
    """Çıxışlıq hal: Anardan, Caviddən, Dilarədən."""
    for ch in reversed(name.lower()):
        if ch in "aıou":
            return name + "dan"
        if ch in "əeiöü":
            return name + "dən"
    return name + "dən"


def mcq(t, a, d, why="", code=None):
    d = [x for x in dict.fromkeys(map(str, d)) if x != str(a)]
    if len(d) < 4:
        raise Bad
    return dict(kind="mcq", t=t, a=str(a), d=d[:4], why=why, code=code)


def op(t, ans, why="", code=None):
    return dict(kind="open", t=t, ans=str(ans), why=why, code=code)


def near(v, lo=None):
    return [x for x in [v + 1, v - 1, v + 2, v - 2, v * 2, v + 3] if (lo is None or x >= lo) and x != v]


# ---------------- ardıcıllıqlar ----------------
def _seq(r, level):
    k = r.randint(0, 4)
    if level == 0:
        if k == 0:
            a, d = r.randint(1, 30), r.choice([3, 4, 5, 6, 7, 9, 11])
            s, why = [a + d * i for i in range(6)], f"Hər hədd əvvəlkindən {d} vahid böyükdür."
        elif k == 1:
            a, q = r.randint(1, 5), r.choice([2, 3])
            s, why = [a * q ** i for i in range(6)], f"Hər hədd əvvəlkinin {q} mislidir."
        elif k == 2:
            a, d1, d2 = r.randint(1, 20), r.randint(2, 6), r.randint(-4, -1)
            s = [a]
            for i in range(5):
                s.append(s[-1] + (d1 if i % 2 == 0 else d2))
            why = f"Növbə ilə +{d1} və {d2} əlavə olunur."
        elif k == 3:
            o = r.randint(1, 4)
            s, why = [(i + o) ** 2 for i in range(6)], "Ardıcıl natural ədədlərin kvadratlarıdır."
        else:
            a, d = r.randint(1, 10), r.randint(1, 3)
            s = [a]
            for i in range(5):
                s.append(s[-1] + d + i)
            why = f"Fərqlər {d}, {d + 1}, {d + 2}, ... şəklində 1-1 artır."
    elif level == 1:
        if k == 0:
            a, b = r.randint(1, 5), r.randint(1, 5)
            s = [a, b]
            for _ in range(4):
                s.append(s[-1] + s[-2])
            why = "Hər hədd əvvəlki iki həddin cəmidir."
        elif k == 1:
            a, m, c = r.randint(1, 5), 2, r.choice([1, -1, 2])
            s = [a]
            for _ in range(5):
                s.append(s[-1] * m + c)
            why = f"Hər hədd əvvəlkinin 2 misli {'+' if c > 0 else '−'} {abs(c)}-dir."
        elif k == 2:
            a1, d1, a2, d2 = r.randint(1, 10), r.randint(2, 5), r.randint(20, 40), -r.randint(2, 5)
            s = []
            for i in range(3):
                s += [a1 + d1 * i, a2 + d2 * i]
            why = "İki ardıcıllıq növbələşir: tək yerlərdə artan, cüt yerlərdə azalan."
        elif k == 3:
            o = r.randint(1, 3)
            s, why = [(i + o) ** 3 for i in range(5)], "Ardıcıl natural ədədlərin kublarıdır."
        else:
            a = r.randint(1, 4)
            s = [a]
            for i in range(5):
                s.append(s[-1] * (i + 2))
            why = "Hədd növbə ilə 2, 3, 4, 5, ... ədədlərinə vurulur."
    else:
        if k == 0:
            o, c = r.randint(1, 3), r.choice([1, -1, 2])
            s, why = [(i + o) ** 2 + c * (i + o) for i in range(6)], f"n² {'+' if c > 0 else '−'} {abs(c)}·n düsturu ilə alınır (n = {o}, {o + 1}, ...)."
        elif k == 1:
            a, m, c = r.randint(2, 5), 3, r.choice([-1, -2, 1])
            s = [a]
            for _ in range(5):
                s.append(s[-1] * m + c)
            why = f"Hər hədd əvvəlkinin 3 misli {'+' if c > 0 else '−'} {abs(c)}-dir."
        elif k == 2:
            a, b, c = r.randint(1, 3), r.randint(1, 3), r.randint(1, 3)
            s = [a, b, c]
            for _ in range(3):
                s.append(s[-1] + s[-2] + s[-3])
            why = "Hər hədd əvvəlki üç həddin cəmidir."
        elif k == 3:
            s, why = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29][r.randint(0, 3):][:6], "Ardıcıl sadə ədədlərdir."
        else:
            a, d = r.randint(1, 5), r.randint(1, 3)
            s = [a]
            diffs = []
            dd = d
            for i in range(5):
                diffs.append(dd)
                s.append(s[-1] + dd)
                dd *= 2
            why = f"Fərqlər hər dəfə ikiqat artır: {', '.join(map(str, diffs[:4]))}, ..."
    return s, why


def c_seq(r, level=0, closed=True):
    s, why = _seq(r, level)
    shown, ans = s[:-1], s[-1]
    t = f"Ardıcıllığın növbəti həddini tapın: {', '.join(map(str, shown))}, ?"
    if closed:
        return mcq(t, ans, near(ans) + [ans + shown[-1] - shown[-2]], why)
    return op(t, ans, why)


# ---------------- doğruluq cədvəli ----------------
def _ev(f, env):
    return eval(f, {}, env)


def _fmt(f):
    return (f.replace(" and ", " ∧ ").replace(" or ", " ∨ ").replace("not ", "¬").replace(" <= ", " → ").replace(" == ", " ↔ ").replace(" != ", " ⊕ "))


ATOMS = ["p", "q", "r"]


def _rand_formula(r, depth, atoms):
    if depth == 0 or r.random() < 0.25:
        a = r.choice(atoms)
        return a if r.random() < 0.7 else f"(not {a})"
    opn = r.choice(["and", "or", "<=", "==", "not"])
    if opn == "not":
        return f"(not {_rand_formula(r, depth - 1, atoms)})"
    return f"({_rand_formula(r, depth - 1, atoms)} {opn} {_rand_formula(r, depth - 1, atoms)})"


def c_truth_count(r, level=0, closed=True):
    atoms = ATOMS[:2] if level == 0 else ATOMS
    depth = [1, 2, 3][level]
    ops = {0: ["and", "or"], 1: ["and", "or", "<="], 2: ["and", "or", "<=", "=="]}[level]
    f = _rand_formula(r, depth, atoms)
    if not any(o in f for o in ops) or (level == 0 and ("<=" in f or "==" in f)) or (level == 1 and "==" in f):
        raise Bad
    rows = list(itertools.product([False, True], repeat=len(atoms)))
    cnt = sum(_ev(f, dict(zip(atoms, v))) for v in rows)
    if cnt in (0, len(rows)) and r.random() < 0.7:
        raise Bad
    t = f"{', '.join(atoms)} dəyişənlərinin bütün {len(rows)} mümkün dəyər dəstindən neçəsində {_fmt(f)} ifadəsi doğrudur (1)?"
    why = "∧ — «və», ∨ — «və ya», ¬ — inkar, → — implikasiya (yalnız 1 → 0 halında yalandır), ↔ — ekvivalentlik."
    if closed:
        return mcq(t, cnt, [x for x in near(cnt, 0) if x <= len(rows)] + [len(rows) - cnt], why)
    return op(t, cnt, why)


def c_eval(r, closed=True):
    atoms = ATOMS
    f = _rand_formula(r, 2, atoms)
    vals = [r.choice([0, 1]) for _ in atoms]
    res = int(_ev(f, dict(zip(atoms, map(bool, vals)))))
    t = f"p = {vals[0]}, q = {vals[1]}, r = {vals[2]} olduqda {_fmt(f)} ifadəsinin qiyməti nədir? (1 və ya 0 yazın)"
    if closed:
        raise Bad
    return op(t, res, "Mötərizələrdən başlayaraq addım-addım hesablayın: → yalnız 1 → 0 halında 0-dır.")


EQUIV = [("(not (p and q))", ["((not p) or (not q))"], ["((not p) and (not q))", "((not p) or q)", "(not (p or q))", "(p or (not q))", "((not p) and q)"]),
         ("(not (p or q))", ["((not p) and (not q))"], ["((not p) or (not q))", "((not p) and q)", "(not (p and q))", "(p and (not q))", "((not p) or q)"]),
         ("(p <= q)", ["((not p) or q)"], ["(p or (not q))", "(q <= p)", "((not p) and q)", "(p and (not q))", "(not (p <= (not q)))"]),
         ("(p <= q)", ["((not q) <= (not p))"], ["((not p) <= (not q))", "(q <= p)", "(p and q)", "((not p) and q)", "(q or (not p) or (p and q) or (not q))"]),
         ("(not (p <= q))", ["(p and (not q))"], ["((not p) and q)", "((not p) or q)", "(not p) <= (not q)", "(p or (not q))", "((not p) and (not q))"]),
         ("(p == q)", ["((p <= q) and (q <= p))"], ["((p <= q) or (q <= p))", "(p and q)", "(p != q)", "((not p) or q)", "((p or q) and (not (p and q)))"]),
         ("(p != q)", ["((p or q) and (not (p and q)))"], ["((p and q) or ((not p) and (not q)))", "(p or q)", "(p == q)", "((not p) or (not q))", "(p and (not q))"]),
         ("(p and (q or r))", ["((p and q) or (p and r))"], ["((p and q) or r)", "((p or q) and (p or r))", "(p or (q and r))", "((p and q) and r)", "(p and q and (not r))"]),
         ("(p or (q and r))", ["((p or q) and (p or r))"], ["((p or q) and r)", "((p and q) or (p and r))", "(p and (q or r))", "((p or q) or r)", "((p or q) and (not r))"]),
         ("((p and q) <= r)", ["(p <= (q <= r))"], ["((p <= q) <= r)", "((p or q) <= r)", "(p and (q <= r))", "((p <= r) and (q <= r))", "(r <= (p and q))"])]


def _equiv(f, g, atoms=("p", "q", "r")):
    return all(_ev(f, dict(zip(atoms, v))) == _ev(g, dict(zip(atoms, v))) for v in itertools.product([False, True], repeat=3))


def c_equiv(r, closed=True):
    base, oks, cands = r.choice(EQUIV)
    ok = r.choice(oks)
    wrong = [c for c in cands if not _equiv(base, c)]
    assert _equiv(base, ok)
    if len(wrong) < 4:
        raise Bad
    return mcq(f"Hansı ifadə {_fmt(base)} ifadəsinə ekvivalentdir?", _fmt(ok), [_fmt(w) for w in r.sample(wrong, 4)],
               "İki ifadə bütün dəyər dəstlərində eyni qiymət alırsa, ekvivalentdir (De Morqan, implikasiya, paylanma qanunları).")


# ---------------- cəngavərlər və yalançılar ----------------
def _kk_statements(names):
    """(mətn, funksiya(env)) — env[ad] True: cəngavər."""
    st = []
    for a in names:
        for b in names:
            if a == b:
                st.append((a, f"Mən yalançıyam.", None))
                continue
            st.append((a, f"{b} cəngavərdir.", lambda e, b=b: e[b]))
            st.append((a, f"{b} yalançıdır.", lambda e, b=b: not e[b]))
            st.append((a, f"{b} ilə mən eyni tipdənik.", lambda e, a=a, b=b: e[a] == e[b]))
            st.append((a, f"{b} ilə mən fərqli tipdənik.", lambda e, a=a, b=b: e[a] != e[b]))
            st.append((a, f"Ya mən, ya da {b} yalançıdır (ən azı biri).", lambda e, a=a, b=b: (not e[a]) or (not e[b])))
            st.append((a, f"{b} ilə mən hər ikimiz cəngavərik.", lambda e, a=a, b=b: e[a] and e[b]))
        st.append((a, "Aramızda ən azı bir yalançı var.", lambda e: not all(e.values())))
        st.append((a, "Aramızda düz bir cəngavər var.", lambda e: sum(e.values()) == 1))
    return [s for s in st if s[2] is not None]


def c_knights(r, n=2, closed=True):
    names = r.sample(PEOPLE, n)
    pool = _kk_statements(names)
    for _ in range(60):
        chosen = []
        for a in names:
            opts = [s for s in pool if s[0] == a]
            chosen.append(r.choice(opts))
        sols = []
        for vals in itertools.product([True, False], repeat=n):
            e = dict(zip(names, vals))
            if all(e[a] == f(e) for a, txt, f in chosen):
                sols.append(e)
        if len(sols) == 1:
            break
    else:
        raise Bad
    sol = sols[0]
    text = "Adada cəngavərlər (həmişə doğru danışır) və yalançılar (həmişə yalan danışır) yaşayır.\n" + "\n".join(f"{a}: «{txt}»" for a, txt, f in chosen)

    def desc(e):
        kn = [x for x in names if e[x]]
        if not kn:
            return "heç kim"
        if len(kn) == len(names):
            return "hamısı"
        return "yalnız " + " və ".join(kn) if len(kn) == 1 else " və ".join(kn)
    ans = desc(sol)
    all_desc = [desc(dict(zip(names, v))) for v in itertools.product([True, False], repeat=n)]
    t = "Kim(lər) cəngavərdir?"
    why = "Bütün mümkün variantlar yoxlanır: hər kəsin sözü onun tipinə uyğun olmalıdır. Yalnız bir variant bütün şərtləri ödəyir."
    if closed:
        return mcq(t, ans, [d for d in all_desc if d != ans] + ["müəyyən etmək olmaz"], why, code=text)
    k = sum(sol.values())
    return op("Neçə nəfər cəngavərdir?", k, why, code=text)


# ---------------- sıralama tapmacaları ----------------
def _clues(names):
    cl = []
    for a in names:
        for b in names:
            if a == b:
                continue
            cl.append((f"{a} {_abl(b)} əvvəl dayanıb.", lambda p, a=a, b=b: p.index(a) < p.index(b)))
            cl.append((f"{a} {_abl(b)} dərhal sonra dayanıb.", lambda p, a=a, b=b: p.index(a) == p.index(b) + 1))
            if a < b:
                cl.append((f"{a} ilə {b} yan-yanadır.", lambda p, a=a, b=b: abs(p.index(a) - p.index(b)) == 1))
                cl.append((f"{a} ilə {b} yan-yana deyil.", lambda p, a=a, b=b: abs(p.index(a) - p.index(b)) != 1))
        n = len(names)
        cl.append((f"{a} birinci deyil.", lambda p, a=a: p.index(a) != 0))
        cl.append((f"{a} sonuncu deyil.", lambda p, a=a, n=n: p.index(a) != n - 1))
        cl.append((f"{a} birincidir.", lambda p, a=a: p.index(a) == 0))
        cl.append((f"{a} sonuncudur.", lambda p, a=a, n=n: p.index(a) == n - 1))
    return cl


def c_order(r, n=4, closed=True):
    names = r.sample(PEOPLE, n)
    pool = _clues(names)
    perms = list(itertools.permutations(names))
    for _ in range(80):
        chosen = []
        cand = perms
        while len(cand) > 1 and len(chosen) < n + 2:
            c = r.choice(pool)
            if c in chosen:
                continue
            nxt = [p for p in cand if c[1](p)]
            if not nxt or len(nxt) == len(cand):
                continue
            chosen.append(c)
            cand = nxt
        if len(cand) == 1:
            break
    else:
        raise Bad
    sol = cand[0]
    # artıq ipuclarını atmırıq; amma «birincidir/sonuncudur» ilə birbaşa cavab verilən mövqe soruşulmasın
    k = r.randrange(n)
    if any(txt == f"{sol[k]} birincidir." or txt == f"{sol[k]} sonuncudur." for txt, _ in chosen):
        raise Bad
    text = f"{n} nəfər ({', '.join(sorted(names))}) növbədə dayanıb. Məlumdur ki:\n" + "\n".join(f"– {txt}" for txt, _ in chosen)
    t = f"Növbədə {['birinci', 'ikinci', 'üçüncü', 'dördüncü', 'beşinci'][k]} yerdə kim dayanıb?"
    why = "Bütün mümkün düzülüşlər yoxlanır; ipuclarının hamısını ödəyən yeganə düzülüş: " + ", ".join(sol) + "."
    if closed:
        return mcq(t, sol[k], [x for x in names if x != sol[k]] + ["müəyyən etmək olmaz"], why, code=text)
    raise Bad


def c_order_pos(r, n=5):
    names = r.sample(PEOPLE, n)
    d = c_order(r, n=n, closed=True)
    return d


# ---------------- sillogizmlər (Venn modelləri ilə) ----------------
NOUNS = [("həkim", "həkimlər"), ("idmançı", "idmançılar"), ("musiqiçi", "musiqiçilər"), ("tələbə", "tələbələr"), ("rəssam", "rəssamlar"), ("şahmatçı", "şahmatçılar")]


def _models(require_nonempty):
    regions = list(itertools.product([0, 1], repeat=3))  # (A, B, C) üzvlüyü
    for occ in itertools.product([False, True], repeat=8):
        sets = [set(i for i, rg in enumerate(regions) if occ[i] and rg[k]) for k in range(3)]
        if require_nonempty and not all(sets):
            continue
        yield sets


def _prop(kind, x, y):
    if kind == "all":
        return lambda S: S[x] <= S[y]
    if kind == "no":
        return lambda S: not (S[x] & S[y])
    if kind == "some":
        return lambda S: bool(S[x] & S[y])
    return lambda S: bool(S[x] - S[y])  # some x are not y


def _say(kind, x, y, nn):
    X, Y = nn[x], nn[y]
    return {"all": f"Bütün {X[1]} {Y[0]}dır" if False else f"Bütün {X[1]} {Y[1]}dır.",
            "no": f"Heç bir {X[0]} {Y[0]} deyil.", "some": f"Bəzi {X[1]} {Y[1]}dır.", "somenot": f"Bəzi {X[1]} {Y[0]} deyil."}[kind]


def _az(s):
    # sadə ahəng: «idmançılardır», «həkimlərdir», «musiqiçilərdir»
    for a, b in [("lardır", "lardır"), ("lərdır", "lərdir")]:
        s = s.replace(a, b)
    return s


def c_syllogism(r, closed=True):
    nn = r.sample(NOUNS, 3)
    kinds = ["all", "no", "some", "somenot"]
    for _ in range(80):
        p1 = (r.choice(kinds), 0, 1)
        p2 = (r.choice(kinds), 1, 2) if r.random() < 0.5 else (r.choice(kinds), 2, 1)
        prem = [_prop(*p1), _prop(*p2)]
        cands = [(k, x, y) for k in kinds for x, y in [(0, 2), (2, 0)]]
        valid, invalid = [], []
        for c in cands:
            f = _prop(*c)
            v1 = all(f(S) for S in _models(True) if all(p(S) for p in prem))
            v2 = all(f(S) for S in _models(False) if all(p(S) for p in prem))
            ex = any(all(p(S) for p in prem) for S in _models(True))
            if not ex:
                break
            if v1 and v2:
                valid.append(c)
            elif not v1 and not v2:
                invalid.append(c)
        else:
            if len(valid) == 1 and len(invalid) >= 4:
                break
    else:
        raise Bad
    text = _az(_say(*p1, nn)) + "\n" + _az(_say(*p2, nn))
    ans = _az(_say(*valid[0], nn))
    wrong = [_az(_say(*c, nn)) for c in invalid]
    r.shuffle(wrong)
    return mcq("Verilən iki müddəadan hansı nəticə mütləq çıxır?", ans, wrong, "Nəticə müddəaların doğru olduğu bütün mümkün hallarda (Venn diaqramının bütün variantlarında) doğru olmalıdır.", code=text)


# ---------------- həftə günləri, Dirixle ----------------
def c_days(r, level=0, closed=True):
    d0 = r.randrange(7)
    if level == 0:
        n = r.randint(10, 60)
        t = f"Bu gün {DAYS_COP[d0]}. {n} gün sonra həftənin hansı günü olacaq?"
        ans = DAYS[(d0 + n) % 7]
    else:
        n = r.randint(100, 1000)
        back = r.random() < 0.5
        t = f"Bu gün {DAYS_COP[d0]}. {n} gün əvvəl həftənin hansı günü idi?" if back else f"Bu gün {DAYS_COP[d0]}. {n} gün sonra həftənin hansı günü olacaq?"
        ans = DAYS[(d0 - n) % 7] if back else DAYS[(d0 + n) % 7]
    why = "Hər 7 gündən bir həftə günü təkrarlanır; günlərin sayının 7-yə bölünməsindən qalığa baxılır."
    if closed:
        return mcq(t, ans, [d for d in DAYS if d != ans], why)
    raise Bad


def c_pigeon(r, level=0, closed=True):
    colors = r.randint(3, 5)
    k = 2 if level == 0 else r.randint(3, 4)
    names = ["qırmızı", "mavi", "yaşıl", "sarı", "qara"][:colors]
    if level < 2:
        ans = colors * (k - 1) + 1
        t = f"Qutuda {', '.join(names)} rəngli çoxlu kürə var. Baxmadan ən azı neçə kürə götürmək lazımdır ki, aralarında mütləq {k} eyni rəngli kürə olsun?"
        why = f"Ən pis halda hər rəngdən {k - 1} kürə götürülür ({colors}·{k - 1}); növbəti kürə mütləq {k}-cini tamamlayır."
    else:
        counts = [r.randint(3, 9) for _ in range(colors)]
        tgt = r.randrange(colors)
        need = r.randint(2, min(3, counts[tgt]))
        ans = sum(counts) - counts[tgt] + need
        t = (f"Qutuda {', '.join(f'{c} {n}' for c, n in zip(counts, names))} kürə var. Baxmadan ən azı neçə kürə götürmək lazımdır ki, aralarında "
             f"mütləq {need} {names[tgt]} kürə olsun?")
        why = f"Ən pis halda əvvəlcə {names[tgt]} olmayan bütün kürələr ({sum(counts) - counts[tgt]}), sonra {need} {names[tgt]} kürə götürülür."
    if closed:
        return mcq(t, ans, near(ans, 1), why)
    return op(t, ans, why)


def tpl(f, **kw):
    return lambda r: f(r, **kw)


K_BEGIN = mcqs([
    ("«Bütün pişiklər heyvandır. Mırmır pişikdir.» Hansı nəticə doğrudur?", "Mırmır heyvandır.", ["Bütün heyvanlar pişikdir.", "Mırmır pişik deyil.", "Bəzi heyvanlar pişik deyil.", "Mırmır heyvan deyil."]),
    ("«Yağış yağırsa, yol yaş olur. Yol yaş deyil.» Hansı nəticə doğrudur?", "Yağış yağmır.", ["Yağış yağır.", "Yol qurudur, deməli yağış yağacaq.", "Heç nə demək olmaz.", "Yol yaşdır."]),
    ("«Əgər A, onda B» müddəasının əksi (kontrapozisiyası) hansıdır?", "Əgər B deyilsə, onda A deyil.", ["Əgər B, onda A.", "Əgər A deyilsə, onda B deyil.", "A və B.", "Əgər A, onda B deyil."]),
    ("«Bütün quşlar uçur» müddəasının inkarı hansıdır?", "Ən azı bir quş uçmur.", ["Heç bir quş uçmur.", "Bütün quşlar uçmur.", "Bəzi quşlar uçur.", "Quşlar uçmağı sevmir."]),
    ("Hansı ifadə həmişə doğrudur (tavtologiya)?", "p ∨ ¬p", ["p ∧ ¬p", "p → ¬p", "p ∧ q", "p ↔ ¬p"]),
    ("Hansı ifadə həmişə yalandır (ziddiyyət)?", "p ∧ ¬p", ["p ∨ ¬p", "p → p", "¬(p ∧ ¬p)", "p ∨ q"]),
    ("Əgər «p ∧ q» doğrudursa, hansı mütləq doğrudur?", "p doğrudur", ["p yalandır", "q yalandır", "¬q doğrudur", "p ↔ ¬q doğrudur"]),
    ("Əgər «p ∨ q» yalandırsa, hansı mütləq doğrudur?", "həm p, həm də q yalandır", ["p doğrudur", "q doğrudur", "ən azı biri doğrudur", "p ∧ q doğrudur"]),
    ("Sona Anarın anasıdır, Anar isə Kamalın atasıdır. Sona Kamalın kimidir?", "nənəsi", ["anası", "bibisi", "xalası", "bacısı"]),
    ("5 maşın 5 dəqiqədə 5 detal hazırlayır. 100 maşın 100 detalı neçə dəqiqəyə hazırlayar?", "5", ["100", "20", "1", "50"]),
])
K_MID = mcqs([
    ("«p → q» yalandırsa, hansı doğrudur?", "p doğru, q yalandır", ["p yalan, q doğrudur", "hər ikisi yalandır", "hər ikisi doğrudur", "p yalandır"]),
    ("«Heç bir A B deyil» müddəasından hansı mütləq çıxır?", "Heç bir B A deyil.", ["Bütün B-lər A-dır.", "Bəzi A-lar B-dir.", "Bəzi B-lər A-dır.", "Bütün A-lar B-dir."]),
    ("«Bəzi A-lar B-dir» müddəasından hansı mütləq çıxır?", "Bəzi B-lər A-dır.", ["Bütün A-lar B-dir.", "Bəzi A-lar B deyil.", "Bütün B-lər A-dır.", "Heç bir B A deyil."]),
    ("Üç qutudan birində qızıl var. Qutularda yazılıb: 1) «Qızıl burdadır», 2) «Qızıl burda deyil», 3) «Qızıl 1-ci qutuda deyil». Yalnız bir yazı doğrudursa, qızıl hansı qutudadır?", "2-ci qutuda", ["1-ci qutuda", "3-cü qutuda", "heç birində", "müəyyən etmək olmaz"]),
    ("Saat 3:15-də saat və dəqiqə əqrəbləri arasındakı bucaq neçə dərəcədir?", "7.5", ["0", "15", "22.5", "90"]),
    ("Bir ailədə 4 qardaşın hər birinin bir bacısı var. Ailədə neçə uşaq var?", "5", ["8", "4", "6", "9"]),
    ("¬(p → q) ifadəsi hansına ekvivalentdir?", "p ∧ ¬q", ["¬p ∧ q", "¬p ∨ q", "p ∨ ¬q", "¬p → ¬q"]),
    ("«Yalnız imtahandan keçənlər sertifikat alır» müddəası hansına ekvivalentdir?", "Sertifikat alıbsa, imtahandan keçib.", ["İmtahandan keçibsə, sertifikat alıb.", "İmtahandan keçməyibsə, sertifikat alıb.", "Sertifikat almayıbsa, imtahandan keçməyib.", "Hamı sertifikat alır."]),
])
K_ADV = mcqs([
    ("Siyahıda üç cümlə var: 1) «Bu siyahıda düz bir cümlə yalandır», 2) «Bu siyahıda düz iki cümlə yalandır», 3) «Bu siyahıda düz üç cümlə yalandır». Neçə cümlə doğrudur?", "1", ["0", "2", "3", "müəyyən etmək olmaz"]),
    ("12 eyni görünüşlü sikkədən biri saxtadır və digərlərindən yüngüldür. Tərəzidə minimum neçə çəki ilə onu mütləq tapmaq olar?", "3", ["2", "4", "6", "11"]),
    ("¬(p ∨ (q ∧ ¬r)) ifadəsi hansına ekvivalentdir?", "¬p ∧ (¬q ∨ r)", ["¬p ∨ (¬q ∧ r)", "¬p ∧ ¬q ∧ r", "p ∧ (q ∨ ¬r)", "¬p ∧ (q ∨ ¬r)"]),
    ("Monty Hall məsələsində oyunçu ilk seçimini dəyişərsə, qazanma ehtimalı nə qədərdir?", "2/3", ["1/2", "1/3", "1", "3/4"]),
    ("100 nəfərlik qrupda ən azı neçə nəfərin doğum günü eyni aya düşür?", "9", ["8", "10", "12", "2"]),
    ("Üç şalter qonşu otaqdakı bir lampaya bağlıdır; otağa yalnız bir dəfə girə bilərsiniz. Hansı şalterin lampaya bağlı olduğunu mütləq müəyyən etmək üçün ən etibarlı üsul hansıdır?", "Birini bir neçə dəqiqə yandırıb söndürmək, ikincini yandırıb otağa girmək, lampanın istiliyinə də baxmaq", ["Üçünü də yandırıb girmək", "Növbə ilə hər birini yandırıb girmək", "Heç birini yandırmadan girmək", "Mümkün deyil"]),
    ("p → (q → r) ifadəsi hansına ekvivalentdir?", "(p ∧ q) → r", ["(p → q) → r", "(p ∨ q) → r", "p ∧ (q → r)", "r → (p ∧ q)"]),
    ("Bir məntiqçi deyir: «Mənim dediyim hər şey yalandır». Bu cümlə haqqında hansı doğrudur?", "Bu cümlə doğru ola bilməz", ["Bu cümlə mütləq doğrudur", "Məntiqçi həmişə doğru danışır", "Cümlə həm doğru, həm yalan ola bilər", "Bu cümlə tavtologiyadır"]),
])

BEGIN_C = [("seq", tpl(c_seq, level=0)), ("tt", tpl(c_truth_count, level=0)), ("kk", tpl(c_knights, n=2)), ("ord", tpl(c_order, n=3)),
           ("days", tpl(c_days, level=0)), ("pig", tpl(c_pigeon, level=0))] + K_BEGIN
BEGIN_O = [("seq", tpl(c_seq, level=0, closed=False)), ("tt", tpl(c_truth_count, level=0, closed=False)), ("pig", tpl(c_pigeon, level=0, closed=False)),
           ("kk", tpl(c_knights, n=2, closed=False))]
MID_C = [("seq", tpl(c_seq, level=1)), ("tt", tpl(c_truth_count, level=1)), ("eq", c_equiv), ("kk", tpl(c_knights, n=2)), ("ord", tpl(c_order, n=4)),
         ("syl", c_syllogism), ("days", tpl(c_days, level=1)), ("pig", tpl(c_pigeon, level=1))] + K_MID
MID_O = [("seq", tpl(c_seq, level=1, closed=False)), ("tt", tpl(c_truth_count, level=1, closed=False)), ("ev", tpl(c_eval, closed=False)),
         ("kk", tpl(c_knights, n=3, closed=False)), ("pig", tpl(c_pigeon, level=1, closed=False))]
ADV_C = [("seq", tpl(c_seq, level=2)), ("tt", tpl(c_truth_count, level=2)), ("eq", c_equiv), ("kk", tpl(c_knights, n=3)), ("ord", tpl(c_order, n=5)),
         ("syl", c_syllogism), ("pig", tpl(c_pigeon, level=2))] + K_ADV
ADV_O = [("seq", tpl(c_seq, level=2, closed=False)), ("tt", tpl(c_truth_count, level=2, closed=False)), ("ev", tpl(c_eval, closed=False)),
         ("kk", tpl(c_knights, n=3, closed=False)), ("pig", tpl(c_pigeon, level=2, closed=False))]
LEVELS = {"beginner": (BEGIN_C, BEGIN_O), "intermediate": (MID_C, MID_O), "advanced": (ADV_C, ADV_O)}


# ======================= 2-ci dəst =======================
K2_BEGIN = mcqs([
    ("«Bütün güllər çiçəkdir. Bəzi çiçəklər tez solur.» Hansı nəticə mütləq doğrudur?", "Heç biri mütləq çıxmır", ["Bəzi güllər tez solur.", "Bütün güllər tez solur.", "Heç bir gül tez solmur.", "Bütün çiçəklər güldür."]),
    ("Əgər «p» yalan, «q» doğrudursa, «p → q» ifadəsinin qiyməti nədir?", "doğru", ["yalan", "müəyyən deyil", "həm doğru, həm yalan", "p-dən asılıdır"]),
    ("«Hər tələbə imtahan verdi» müddəasının inkarı hansıdır?", "Ən azı bir tələbə imtahan vermədi.", ["Heç bir tələbə imtahan vermədi.", "Bəzi tələbələr imtahan verdi.", "Bütün tələbələr imtahan vermədi.", "Tələbələr imtahandan keçmədi."]),
    ("Bir sinifdə Aynur Nərmindən uzundur, Nərmin isə Ləmandan uzundur. Ən qısa kimdir?", "Ləman", ["Aynur", "Nərmin", "Nərmin və Ləman eyni boydadır", "müəyyən etmək olmaz"]),
    ("Saat 12:00-dan başlayaraq 100 saat sonra saat neçəni göstərəcək (12 saatlıq siferblat)?", "4:00", ["12:00", "8:00", "10:00", "2:00"]),
    ("2, 4, 8, 16 ardıcıllığında hər hədd əvvəlkindən necə alınır?", "2-yə vurmaqla", ["2 əlavə etməklə", "kvadrata yüksəltməklə", "4 əlavə etməklə", "3-ə vurmaqla"]),
    ("Hansı ifadə «p və ya q» ifadəsinin yalan olduğu yeganə halı göstərir?", "p yalan, q yalan", ["p doğru, q yalan", "p yalan, q doğru", "p doğru, q doğru", "belə hal yoxdur"]),
    ("Bir ayda 5 bazar günü ola bilərmi?", "bəli, 29, 30 və ya 31 günlük ayda mümkündür", ["xeyr, heç vaxt", "yalnız fevralda", "yalnız 31 günlük ayda", "yalnız uzun ildə"]),
], tid="k2")
K2_MID = mcqs([
    ("«Əgər yağış yağarsa, oyun ləğv olunur. Oyun ləğv olundu.» Hansı nəticə mütləq doğrudur?", "Heç biri mütləq çıxmır", ["Yağış yağdı.", "Yağış yağmadı.", "Oyun keçirildi.", "Yağış yağacaq."]),
    ("p ↔ q ifadəsi nə vaxt doğrudur?", "p və q eyni qiymət alanda", ["yalnız hər ikisi doğru olanda", "yalnız p doğru olanda", "p və q fərqli olanda", "həmişə"]),
    ("Bir ailədə hər qızın qardaşı qədər bacısı, hər oğlanın isə qardaşından iki dəfə çox bacısı var. Ailədə neçə uşaq var?", "7", ["5", "6", "8", "4"]),
    ("Üç qutu var: «alma», «armud», «qarışıq» yazısı ilə; bütün yazılar səhvdir. Hansı qutudan bir meyvə çıxarmaq bütün qutuları düzgün adlandırmağa imkan verir?", "«qarışıq» yazılı qutudan", ["«alma» yazılı qutudan", "«armud» yazılı qutudan", "hər hansı qutudan", "mümkün deyil"]),
    ("¬p ∨ q ifadəsi hansına ekvivalentdir?", "p → q", ["q → p", "p ∧ ¬q", "¬(p → q)", "p ↔ q"]),
    ("8 eyni görünüşlü topdan biri ağırdır. Tərəzidə minimum neçə çəki ilə onu mütləq tapmaq olar?", "2", ["3", "1", "4", "7"]),
    ("Saat 9:00-da əqrəblər arasındakı kiçik bucaq neçə dərəcədir?", "90", ["270", "45", "180", "120"]),
    ("«Bəzi A-lar B deyil» müddəası ilə hansı müddəa ziddiyyət təşkil edir (biri doğrudursa, digəri yalandır)?", "Bütün A-lar B-dir.", ["Heç bir A B deyil.", "Bəzi A-lar B-dir.", "Bəzi B-lər A deyil.", "Bütün B-lər A-dır."]),
], tid="k2")
K2_ADV = mcqs([
    ("Üç tanrının biri həmişə doğru, biri həmişə yalan danışır, biri isə təsadüfi cavab verir. Bu, hansı məşhur məsələdir?", "«Ən çətin məntiq tapmacası» (Boolos)", ["Monty Hall məsələsi", "Eynşteyn tapmacası", "Hanoy qüllələri", "Dirixle prinsipi"]),
    ("(p → q) ∧ (q → r) olduqda hansı mütləq doğrudur?", "p → r", ["r → p", "q → p", "p ∧ r", "¬p → ¬r"]),
    ("2 ağ və 3 qara papaqdan üçü üç nəfərin başına qoyulub. Hər kəs digər ikisinin papağını görür, öz papağını görmür. Birinci «papağımın rəngini bilmirəm», sonra ikinci də «bilmirəm» deyir. Üçüncünün papağı hansı rəngdədir?", "qara", ["ağ", "müəyyən etmək olmaz", "ya ağ, ya qara — ehtimal 50%", "ağ — çünki birinci də ağ papaqdadır"]),
    ("¬(p ↔ q) ifadəsi hansına ekvivalentdir?", "p ⊕ q (istisna edən «və ya»)", ["p ∧ q", "¬p ∧ ¬q", "p → q", "p ∨ q"]),
    ("100 qapı bağlıdır. 1-ci keçiddə hamısı, 2-cidə hər 2-ci, 3-cüdə hər 3-cü qapının vəziyyəti dəyişdirilir və s. (100 keçid). Sonda neçə qapı açıq qalır?", "10", ["50", "0", "1", "25"]),
    ("Ardıcıllıq: 1, 11, 21, 1211, 111221, ... Növbəti hədd hansıdır?", "312211", ["111222", "1112221", "13112221", "221111"]),
    ("Hansı ifadə tavtologiyadır?", "(p ∧ (p → q)) → q", ["(p → q) → p", "(p ∨ q) → p", "p → (p ∧ q)", "(q → p) → (p → q)"]),
    ("Natural ədəd 4-ə bölünürsə, cütdür. Hansı müddəa da mütləq doğrudur?", "Ədəd təkdirsə, 4-ə bölünmür.", ["Ədəd cütdürsə, 4-ə bölünür.", "Ədəd 4-ə bölünmürsə, təkdir.", "Ədəd təkdirsə, 4-ə bölünür.", "Ədəd 2-yə bölünürsə, 4-ə də bölünür."]),
], tid="k2")
LEVELS2 = {"beginner": (BEGIN_C + K2_BEGIN, BEGIN_O), "intermediate": (MID_C + K2_MID, MID_O), "advanced": (ADV_C + K2_ADV, ADV_O)}
