"""Analitik düşünmə: cavabı dəqiq (Fraction ilə) hesablanan məsələlər — faizlər, orta qiymət, nisbət, hərəkət, iş,
qarışıq, yaş, Venn, cədvəl təhlili, kombinatorika (tam sayma ilə), ehtimal (tam sayma ilə), saat bucağı və s.
Parametrlər elə seçilir ki, cavab tam ədəd və ya sadə kəsr olsun; olmayanlar atılır."""
import itertools
from fractions import Fraction as F
from math import comb, factorial

from skcore import Bad, mcqs

L = "analytic"
NAMES = ["Anar", "Leyla", "Murad", "Aysel", "Kamran", "Nigar", "Elvin", "Sevda"]
MONTHS = ["Yanvar", "Fevral", "Mart", "Aprel", "May", "İyun"]


def mcq(t, a, d, why="", code=None):
    d = [x for x in dict.fromkeys(map(str, d)) if x != str(a)]
    if len(d) < 4:
        raise Bad
    return dict(kind="mcq", t=t, a=str(a), d=d[:4], why=why, code=code)


def op(t, ans, why="", code=None):
    return dict(kind="open", t=t, ans=str(ans), why=why, code=code)


def I(x):
    x = F(x)
    if x.denominator != 1:
        raise Bad
    return int(x)


def fr(x):
    x = F(x)
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def near(v, lo=0):
    return [x for x in [v + 1, v - 1, v + 2, v - 2, v + 5, v - 5, v * 2] if x >= lo and x != v]


def Q(t, ans, wrong, why, closed, code=None):
    return mcq(t, ans, wrong, why, code) if closed else op(t, ans, why, code)


# ======================= BAŞLANĞIC =======================
def b_percent(r, closed=True):
    k = r.randint(0, 2)
    if k == 0:
        n, p = r.choice(range(40, 1001, 20)), r.choice([5, 10, 15, 20, 25, 30, 40, 75])
        v = I(F(n * p, 100))
        t, why = f"{n} ədədinin {p}%-i neçədir?", f"{n} · {p} / 100 = {v}."
        wrong = [n * p // 10, n - v, v + p, n + v]
    elif k == 1:
        price, p = r.choice(range(40, 401, 20)), r.choice([10, 15, 20, 25, 30, 40, 50])
        v = I(F(price * (100 - p), 100))
        t, why = f"Qiyməti {price} manat olan məhsula {p}% endirim edildi. Yeni qiymət neçə manatdır?", f"{price} · (100 − {p}) / 100 = {v}."
        wrong = [price - p, I(F(price * p, 100)), price + I(F(price * p, 100)), v + 10]
    else:
        a = r.choice(range(20, 201, 10))
        p = r.choice([10, 20, 25, 50])
        b = I(F(a * (100 + p), 100))
        t, why = f"Məhsulun qiyməti {a} manatdan {b} manata qalxdı. Qiymət neçə faiz artıb?", f"({b} − {a}) / {a} · 100 = {p}%."
        v = p
        wrong = [b - a, I(F((b - a) * 100, b)) if F((b - a) * 100, b).denominator == 1 else p + 5, p * 2, p + 10]
    return Q(t, v, wrong, why, closed)


def b_average(r, closed=True):
    n = r.randint(4, 6)
    xs = [r.randint(50, 100) for _ in range(n)]
    k = r.randint(0, 1)
    if k == 0:
        if sum(xs) % n:
            raise Bad
        v = sum(xs) // n
        t = f"{n} şagirdin balları: {', '.join(map(str, xs))}. Orta bal neçədir?"
        why = f"Cəm {sum(xs)}, say {n}: {sum(xs)} / {n} = {v}."
        wrong = [sorted(xs)[n // 2], max(xs) - min(xs), v + 1, v - 1, v + 2]
    else:
        target = r.randint(70, 90)
        v = target * (n + 1) - sum(xs)
        if not (0 <= v <= 100):
            raise Bad
        t = f"Şagirdin {n} testdən aldığı ballar: {', '.join(map(str, xs))}. Növbəti testdən neçə bal alsa, {n + 1} testin orta balı {target} olar?"
        why = f"Lazım olan cəm {target}·{n + 1} = {target * (n + 1)}; indiki cəm {sum(xs)}; fərq {v}."
        wrong = [target, target * n - sum(xs) + target, v + target // 10, v - 5, v + 5]
    return Q(t, v, wrong, why, closed)


def b_speed(r, closed=True):
    v_, h = r.choice([40, 50, 60, 70, 80, 90]), r.choice([F(1, 2), 1, F(3, 2), 2, 3, F(5, 2)])
    d = I(v_ * h)
    k = r.randint(0, 2)
    hs = fr(h).replace("1/2", "0.5").replace("3/2", "1.5").replace("5/2", "2.5")
    if k == 0:
        t, ans, why = f"Avtomobil {v_} km/saat sürətlə {hs} saat hərəkət etdi. Neçə km yol getdi?", d, f"Yol = sürət × zaman = {v_} · {hs} = {d} km."
        wrong = [v_ + d, I(v_ * 2), d + 10, d - 10]
    elif k == 1:
        t, ans, why = f"Avtomobil {d} km yolu {hs} saata getdi. Orta sürəti neçə km/saatdır?", v_, f"Sürət = yol / zaman = {d} / {hs} = {v_}."
        wrong = [d, v_ + 10, v_ - 10, I(d * 2)]
    else:
        mins = I(h * 60)
        t, ans, why = f"Avtomobil {v_} km/saat sürətlə {d} km yol getdi. Yol neçə dəqiqə çəkdi?", mins, f"Zaman = {d} / {v_} saat = {mins} dəqiqə."
        wrong = [mins + 30, mins - 15, d, mins + 10]
    return Q(t, ans, wrong, why, closed)


def b_ratio(r, closed=True):
    a, b = r.sample(range(1, 8), 2)
    unit = r.randint(5, 40)
    total = (a + b) * unit
    names = r.sample(NAMES, 2)
    t = f"{names[0]} və {names[1]} {total} manatı {a}:{b} nisbətində bölüşdülər. {names[0]} neçə manat aldı?"
    ans = a * unit
    return Q(t, ans, [b * unit, total // 2 if total % 2 == 0 else ans + unit, ans + unit, ans - unit, total - b], f"Bir hissə {total} / ({a}+{b}) = {unit}; {names[0]}: {a}·{unit} = {ans}.", closed)


def b_time(r, closed=True):
    h1, m1 = r.randint(7, 12), r.choice(range(0, 60, 5))
    dur = r.choice(range(35, 300, 5))
    end = h1 * 60 + m1 + dur
    t = f"Dərs {h1:02d}:{m1:02d}-da başlayıb {end // 60:02d}:{end % 60:02d}-da bitdi. Dərs neçə dəqiqə davam etdi?"
    return Q(t, dur, [dur + 60, dur - 60 if dur > 60 else dur + 30, dur + 10, dur - 5, (end // 60 - h1) * 60], "Bitmə və başlama vaxtlarını dəqiqəyə çevirib fərqini tapın.", closed)


def b_table(r, closed=True):
    m = r.sample(MONTHS, 4)
    vals = r.sample(range(20, 100), 4)
    code = "Ay       | Satış (ədəd)\n" + "\n".join(f"{x:<8} | {v}" for x, v in zip(m, vals))
    k = r.randint(0, 1)
    if k == 0:
        t, ans = "Cədvələ görə 4 ayda cəmi neçə məhsul satılıb?", sum(vals)
        return Q(t, ans, near(ans) + [sum(vals[:3])], "Bütün ayların satışları toplanır.", closed, code)
    i = max(range(4), key=lambda j: vals[j])
    lo = min(vals)
    t, ans = "Ən çox satış olan ayla ən az satış olan ay arasındakı fərq neçədir?", vals[i] - lo
    return Q(t, ans, near(ans) + [vals[i]], "Ən böyük və ən kiçik dəyərin fərqi.", closed, code)


# ======================= ORTA =======================
def m_successive(r, closed=True):
    p, q = r.choice([10, 20, 25, 30, 50]), r.choice([10, 20, 25, 40, 50])
    net = F(100 + p, 100) * F(100 - q, 100) * 100 - 100
    if net.denominator != 1 or net == 0:
        raise Bad
    n = int(net)
    t = f"Məhsulun qiyməti əvvəlcə {p}% artırıldı, sonra yeni qiymət {q}% endirildi. Son qiymət ilkin qiymətdən neçə faiz fərqlənir? (artımı + ilə, azalmanı − ilə yazın)"
    ans = f"{'+' if n > 0 else '−'}{abs(n)}%"
    alt = p - q
    wrong = [f"{'+' if alt > 0 else '−'}{abs(alt)}%" if alt else "0%", f"{'+' if n < 0 else '−'}{abs(n)}%", f"−{p * q // 100}%", "0%", f"+{p}%"]
    why = f"(1 + {p}/100)·(1 − {q}/100) = {F(100 + p, 100) * F(100 - q, 100)} → {ans}."
    if not closed:
        return op(t.replace("(artımı + ilə, azalmanı − ilə yazın)", "(yalnız ədədi yazın; azalma olarsa − işarəsi ilə, % yazmadan)"), str(n), why)
    return mcq(t, ans, wrong, why)


def m_work(r, closed=True):
    a, b = r.sample([2, 3, 4, 5, 6, 10, 12, 15, 20], 2)
    tog = F(a * b, a + b)
    if tog.denominator not in (1, 2, 4) and not (F(tog * 60).denominator == 1):
        raise Bad
    names = r.sample(NAMES, 2)
    mins = tog * 60
    if mins.denominator != 1:
        raise Bad
    t = f"{names[0]} bir işi {a} saata, {names[1]} isə {b} saata görür. Birlikdə işləsələr, işi neçə dəqiqəyə bitirərlər?"
    ans = int(mins)
    why = f"Birgə məhsuldarlıq 1/{a} + 1/{b} = {F(1, a) + F(1, b)}; zaman = {fr(tog)} saat = {ans} dəqiqə."
    return Q(t, ans, [(a + b) * 30, abs(a - b) * 60 or 30, int(F(a + b, 2) * 60), ans + 30, ans - 12], why, closed)


def m_mixture(r, closed=True):
    m1, c1 = r.choice([100, 200, 300, 400]), r.choice([10, 20, 30, 40])
    m2, c2 = r.choice([100, 200, 300, 500]), r.choice([50, 60, 70, 80])
    c = F(m1 * c1 + m2 * c2, m1 + m2)
    if c.denominator != 1:
        raise Bad
    t = f"{c1}%-li {m1} q duz məhlulu ilə {c2}%-li {m2} q duz məhlulu qarışdırıldı. Alınan məhlulun qatılığı neçə faizdir? (% yazmadan)"
    ans = int(c)
    why = f"Duzun kütləsi: {m1}·{c1}% + {m2}·{c2}% = {F(m1 * c1 + m2 * c2, 100)} q; ümumi kütlə {m1 + m2} q."
    return Q(t, ans, [(c1 + c2) // 2 if (c1 + c2) % 2 == 0 else ans + 3, c1 + c2, ans + 5, ans - 5, ans + 2], why, closed)


def m_ages(r, closed=True):
    child = r.randint(5, 15)
    k = r.choice([3, 4])
    parent = child * k
    yrs = r.randint(3, 15)
    t_ = F(parent + yrs, child + yrs)
    if t_.denominator != 1:
        raise Bad
    m = int(t_)
    names = r.sample(NAMES, 2)
    t = f"Atanın yaşı oğlunun yaşından {k} dəfə çoxdur. {yrs} ildən sonra atanın yaşı oğlunun yaşından {m} dəfə çox olacaq. Oğul indi neçə yaşındadır?"
    ans = child
    why = f"x·{k} + {yrs} = {m}·(x + {yrs}) → x = {child}."
    return Q(t, ans, [child + yrs, parent, child * m, child + 2, child - 2], why, closed)


def m_venn(r, closed=True):
    total = r.randint(30, 60)
    a, b = r.randint(10, total - 5), r.randint(10, total - 5)
    both = r.randint(max(0, a + b - total), min(a, b))
    none = total - (a + b - both)
    k = r.randint(0, 1)
    if k == 0:
        t = f"Sinifdə {total} şagird var. {a} nəfər şahmat, {b} nəfər futbol oynayır, {both} nəfər hər ikisini oynayır. Neçə nəfər heç birini oynamır?"
        ans = none
        wrong = [total - a - b if total > a + b else none + both, total - a, a + b - total if a + b > total else none + 1, none + both, total - both]
    else:
        t = f"Sinifdə {total} şagird var. {a} nəfər şahmat, {b} nəfər futbol oynayır, {none} nəfər heç birini oynamır. Neçə nəfər hər ikisini oynayır?"
        ans = both
        wrong = [a + b - total, total - none, both + none, both + 1, both - 1]
    why = "Daxilolma–xaricolma: |A ∪ B| = |A| + |B| − |A ∩ B|."
    return Q(t, ans, wrong, why, closed)


def m_comb(r, closed=True):
    k = r.randint(0, 2)
    if k == 0:
        n = r.randint(4, 6)
        t, ans = f"{n} nəfər bir sırada neçə müxtəlif üsulla dayana bilər?", factorial(n)
        wrong = [n * n, factorial(n - 1), n * (n - 1), 2 ** n, factorial(n + 1)]
    elif k == 1:
        n, m = r.randint(5, 9), r.randint(2, 3)
        t, ans = f"{n} nəfərdən {m} nəfərlik komanda neçə üsulla seçilə bilər?", comb(n, m)
        wrong = [n * m, comb(n, m) * factorial(m), n ** m, comb(n, m) + n, comb(n, m - 1)]
    else:
        n, m = r.randint(5, 8), r.randint(2, 3)
        t, ans = f"{n} nəfərdən sədr, müavin{' və katib' if m == 3 else ''} ({m} fərqli vəzifə) neçə üsulla seçilə bilər?", comb(n, m) * factorial(m)
        wrong = [comb(n, m), n ** m, n * m, factorial(n), ans // 2]
    return Q(t, ans, wrong, "Sıra vacibdirsə — yerləşdirmə (n!/(n−k)!), vacib deyilsə — kombinasiya (C(n, k)).", closed)


def m_clock(r, closed=True):
    h, m = r.randint(1, 11), r.choice(range(0, 60, 10))
    ang = abs(F(30 * h) + F(m, 2) - 6 * m)
    ang = min(ang, 360 - ang)
    s = fr(ang)
    if "/" in s:
        s = f"{float(ang):g}"
    t = f"Saat {h}:{m:02d}-da saat və dəqiqə əqrəbləri arasındakı kiçik bucaq neçə dərəcədir?"
    why = f"Saat əqrəbi: 30·{h} + 0.5·{m}; dəqiqə əqrəbi: 6·{m}; fərqin modulu (180°-dən böyükdürsə, 360° − fərq)."
    alt = abs(30 * h - 6 * m)
    alt = min(alt, 360 - alt)
    wrong = [f"{alt:g}", f"{float(ang) + 5:g}", f"{float(ang) + 15:g}", f"{360 - float(ang):g}", f"{abs(float(ang) - 10):g}"]
    return Q(t, s, wrong, why, closed)


def m_growth_table(r, closed=True):
    m = MONTHS[:4]
    base = r.choice(range(40, 201, 20))
    vals = [base]
    for _ in range(3):
        p = r.choice([10, 20, 25, -10, -20, 50])
        nv = F(vals[-1] * (100 + p), 100)
        if nv.denominator != 1:
            raise Bad
        vals.append(int(nv))
    code = "Ay       | Gəlir (min manat)\n" + "\n".join(f"{x:<8} | {v}" for x, v in zip(m, vals))
    i = r.randint(1, 3)
    p = I(F((vals[i] - vals[i - 1]) * 100, vals[i - 1]))
    t = f"{m[i - 1]}dan {m[i]}a gəlir neçə faiz dəyişib? (azalma olarsa − ilə yazın, % yazmadan)"
    t = t.replace("Yanvardan", "Yanvardan").replace("Fevraldan", "Fevraldan").replace("Martdan", "Martdan")
    t = t.replace("Fevrala", "Fevrala").replace("Marta", "Marta").replace("Aprela", "Aprelə")
    why = f"({vals[i]} − {vals[i - 1]}) / {vals[i - 1]} · 100 = {p}%."
    wrong = [vals[i] - vals[i - 1], -p, p + 5, p - 5, I(F((vals[i] - vals[i - 1]) * 100, vals[i])) if F((vals[i] - vals[i - 1]) * 100, vals[i]).denominator == 1 else p * 2]
    return Q(t, p, wrong, why, closed, code)


# ======================= İRƏLİ =======================
def a_venn3(r, closed=True):
    while True:
        regions = [r.randint(0, 9) for _ in range(7)]  # a, b, c, ab, ac, bc, abc
        if regions[6] > 0 and all(x > 0 for x in regions[3:6]):
            break
    a_, b_, c_, ab, ac, bc, abc = regions
    A = a_ + ab + ac + abc
    B = b_ + ab + bc + abc
    C = c_ + ac + bc + abc
    AB, AC, BC = ab + abc, ac + abc, bc + abc
    none = r.randint(0, 8)
    total = sum(regions) + none
    t = (f"{total} tələbədən {A} nəfəri ingilis, {B} nəfəri alman, {C} nəfəri fransız dilini bilir. İngilis və alman dilini {AB}, "
         f"ingilis və fransız dilini {AC}, alman və fransız dilini {BC}, hər üç dili isə {abc} nəfər bilir. Bu üç dildən heç birini bilməyən neçə tələbə var?")
    ans = none
    why = "|A ∪ B ∪ C| = |A| + |B| + |C| − |A∩B| − |A∩C| − |B∩C| + |A∩B∩C|."
    wrong = [total - (A + B + C - AB - AC - BC), total - (A + B + C), none + abc, none + 2 * abc, total - (A + B + C - AB - AC - BC + 2 * abc)]
    return Q(t, ans, [w for w in wrong if w >= 0] + [none + 1, none + 3], why, closed)


def a_meeting(r, closed=True):
    v1, v2 = r.sample([40, 50, 60, 70, 80, 90], 2)
    k = r.randint(0, 1)
    if k == 0:
        h = r.choice([F(1, 2), 1, F(3, 2), 2, 3])
        d = I((v1 + v2) * h)
        mins = I(h * 60)
        t = f"Aralarındakı məsafə {d} km olan iki şəhərdən eyni vaxtda bir-birinə doğru iki avtomobil çıxdı: biri {v1} km/saat, digəri {v2} km/saat sürətlə. Neçə dəqiqədən sonra görüşəcəklər?"
        why = f"Yaxınlaşma sürəti {v1 + v2} km/saat; zaman {d}/{v1 + v2} saat = {mins} dəqiqə."
        wrong = [I(F(d * 60, abs(v1 - v2))) if F(d * 60, abs(v1 - v2)).denominator == 1 else mins * 2, mins + 30, mins // 2, mins + 15, mins * 2]
        ans = mins
    else:
        if v1 == v2:
            raise Bad
        fast, slow = max(v1, v2), min(v1, v2)
        lead_h = r.choice([F(1, 2), 1, 2])
        catch = F(slow * lead_h, fast - slow)
        mins = catch * 60
        if mins.denominator != 1:
            raise Bad
        lead_txt = {F(1, 2): "Yarım", F(1): "Bir", F(2): "İki"}[F(lead_h)]
        t = (f"Avtobus {slow} km/saat sürətlə yola çıxdı. {lead_txt} saat sonra eyni yerdən eyni istiqamətdə {fast} km/saat sürətlə avtomobil çıxdı. "
             f"Avtomobil avtobusa neçə dəqiqəyə çatacaq?")
        ans = int(mins)
        why = f"Avtobusun önü {slow}·{fr(lead_h)} km; yaxınlaşma sürəti {fast - slow} km/saat."
        wrong = [I(F(slow * lead_h * 60, fast + slow)) if F(slow * lead_h * 60, fast + slow).denominator == 1 else ans + 20, ans + 30, ans // 2 if ans % 2 == 0 else ans + 10, ans * 2, ans - 10]
    return Q(t, ans, wrong, why, closed)


def a_prob(r, closed=True):
    k = r.randint(0, 2)
    if k == 0:
        red, blue = r.randint(2, 6), r.randint(2, 6)
        tot = red + blue
        p = F(comb(red, 2), comb(tot, 2))
        t = f"Qutuda {red} qırmızı və {blue} mavi kürə var. Baxmadan 2 kürə götürülür. Hər ikisinin qırmızı olması ehtimalı nədir? (sadə kəsr kimi, məsələn 3/10)"
        why = f"C({red},2) / C({tot},2) = {comb(red, 2)}/{comb(tot, 2)}."
        wrong = [F(red, tot) ** 2, F(red, tot), F(red * (red - 1), tot * tot), F(comb(red, 2) + comb(blue, 2), comb(tot, 2)), F(red, tot) * F(red, tot - 1)]
    elif k == 1:
        target = r.randint(4, 10)
        cnt = sum(1 for a, b in itertools.product(range(1, 7), repeat=2) if a + b == target)
        p = F(cnt, 36)
        t = f"İki zər atılır. Düşən xalların cəminin {target} olması ehtimalı nədir? (sadə kəsr kimi)"
        why = f"36 bərabər imkanlı nəticədən {cnt}-i əlverişlidir."
        wrong = [F(1, 11), F(cnt, 18), F(cnt + 1, 36), F(1, 6), F(cnt, 30)]
    else:
        n = r.randint(3, 5)
        m = r.randint(1, n - 1)
        p = F(comb(n, m), 2 ** n)
        t = f"Sikkə {n} dəfə atılır. Düz {m} dəfə gerb düşməsi ehtimalı nədir? (sadə kəsr kimi)"
        why = f"C({n},{m}) / 2^{n} = {comb(n, m)}/{2 ** n}."
        wrong = [F(m, n), F(1, 2 ** n), F(comb(n, m), 2 ** (n + 1)), F(1, 2), F(comb(n, m) + 1, 2 ** n)]
    ans = fr(p)
    return Q(t, ans, [fr(w) for w in wrong if w != p], why, closed)


def a_committee(r, closed=True):
    men, women = r.randint(3, 6), r.randint(2, 5)
    k = r.randint(3, 4)
    people = ["m"] * men + ["w"] * women
    cnt = sum(1 for c in itertools.combinations(range(men + women), k) if any(people[i] == "w" for i in c))
    t = f"{men} oğlan və {women} qızdan {k} nəfərlik komanda seçilir. Komandada ən azı bir qız olan neçə müxtəlif seçim var?"
    why = f"Bütün seçimlər C({men + women},{k}) = {comb(men + women, k)}; heç qız olmayanlar C({men},{k}) = {comb(men, k)}; fərq {cnt}."
    return Q(t, cnt, [comb(men + women, k), women * comb(men + women - 1, k - 1), comb(men + women, k) - comb(women, k), cnt + 1, comb(women, 1) * comb(men, k - 1)], why, closed)


def a_compound(r, closed=True):
    p = r.choice([10, 20, 50])
    n = r.randint(2, 3)
    base = r.choice([1000, 2000, 5000, 8000, 10000])
    v = F(base) * F(100 + p, 100) ** n
    if v.denominator != 1:
        raise Bad
    t = f"Bank əmanətinə hər il {p}% mürəkkəb faiz hesablanır. {base} manat {n} ildən sonra neçə manat olacaq?"
    simple = base + base * p * n // 100
    why = f"{base} · (1 + {p}/100)^{n} = {int(v)}."
    return Q(t, int(v), [simple, int(v) + base * p // 100, int(F(base) * F(100 + p, 100) ** (n - 1)), int(v) - 100, int(v) + 100], why, closed)


def a_optimize(r, closed=True):
    """Ən ucuz alış: paketlər brute-force ilə yoxlanır."""
    need = r.randint(20, 45)
    packs = sorted(r.sample([(5, r.randint(8, 12)), (10, r.randint(15, 22)), (3, r.randint(5, 8)), (12, r.randint(18, 26))], 3))
    best = None
    for combo in itertools.product(*[range(0, need // s + 2) for s, _ in packs]):
        qty = sum(c * s for c, (s, _) in zip(combo, packs))
        if qty >= need:
            cost = sum(c * p for c, (_, p) in zip(combo, packs))
            best = cost if best is None else min(best, cost)
    t = (f"Mağazada dəftərlər paketlərlə satılır: " + ", ".join(f"{s} ədədlik paket — {p} manat" for s, p in packs) +
         f". Ən azı {need} dəftər almaq üçün minimum neçə manat xərcləmək lazımdır?")
    greedy = None
    s_, p_ = min(packs, key=lambda sp: F(sp[1], sp[0]))
    greedy = -(-need // s_) * p_
    why = "Bütün paket kombinasiyaları yoxlanır və ən azı tələb olunan sayı verən ən ucuz kombinasiya seçilir."
    return Q(t, best, [greedy, best + 1, best + 2, best - 1, best + 5], why, closed)


def a_schedule(r, closed=True):
    a, b = r.sample([4, 6, 8, 9, 10, 12, 15], 2)
    from math import lcm
    L_ = lcm(a, b)
    d0 = r.randint(1, 10)
    t = f"Bir avtobus dayanacaqdan hər {a} dəqiqədən, digəri hər {b} dəqiqədən bir yola düşür. Saat 08:{d0:02d}-da hər ikisi eyni vaxtda yola düşdü. Növbəti dəfə eyni vaxtda saat neçədə yola düşəcəklər?"
    tm = 8 * 60 + d0 + L_
    ans = f"{tm // 60:02d}:{tm % 60:02d}"
    alt = [8 * 60 + d0 + a * b, 8 * 60 + d0 + a + b, 8 * 60 + d0 + max(a, b), 8 * 60 + d0 + L_ * 2, 8 * 60 + d0 + L_ + 10]
    wrong = [f"{x // 60:02d}:{x % 60:02d}" for x in alt]
    return Q(t, ans, wrong, f"ƏKOB({a}, {b}) = {L_} dəqiqə.", closed)


def tpl(f, **kw):
    return lambda r: f(r, **kw)


K_BEGIN = mcqs([
    ("Bir kitabın qiyməti 12 manatdır. 50 manatla ən çox neçə kitab almaq olar?", "4", ["5", "3", "4.17", "6"]),
    ("Ardıcıl üç natural ədədin cəmi 48-dir. Ən böyüyü neçədir?", "17", ["16", "15", "18", "19"]),
    ("Bir otaqda 4 künc var, hər küncdə 1 pişik oturub, hər pişiyin qarşısında 3 pişik var. Otaqda neçə pişik var?", "4", ["12", "16", "3", "8"]),
    ("Bir lent 10 hissəyə bölünür, hər kəsik 1 dəqiqə çəkir. Bütün kəsiklər neçə dəqiqə çəkər?", "9", ["10", "11", "5", "20"]),
    ("Pilləkənin hər pilləsi 20 sm-dir. 1-ci mərtəbədən 4-cü mərtəbəyə qalxmaq üçün 60 pillə lazımdır. 1-ci mərtəbədən 7-ci mərtəbəyə neçə pillə var?", "120", ["105", "140", "100", "90"]),
    ("Bir ailədə 3 uşaq var. Hər uşaq digərlərinə bir hədiyyə verdi. Cəmi neçə hədiyyə verildi?", "6", ["3", "9", "4", "5"]),
])
K_MID = mcqs([
    ("Gölməçədəki suzanbaqların sahəsi hər gün iki dəfə artır və 30 gündə bütün gölü örtür. Gölün yarısı neçənci gündə örtülmüşdü?", "29", ["15", "28", "20", "16"]),
    ("Bir velosipedçi yolun yarısını 10 km/saat, qalan yarısını 30 km/saat sürətlə getdi. Orta sürəti neçə km/saatdır?", "15", ["20", "25", "18", "12"]),
    ("Bir məhsul 20% endirimlə 80 manata satılır. Endirimdən əvvəl qiyməti neçə manat idi?", "100", ["96", "64", "120", "84"]),
    ("Topun və çubuğun birlikdə qiyməti 1.10 manatdır. Çubuq topdan 1 manat bahadır. Top neçə qəpikdir?", "5", ["10", "1", "15", "50"]),
    ("Ardıcıl 5 tək ədədin cəmi 75-dir. Ən kiçiyi neçədir?", "11", ["13", "15", "9", "7"]),
    ("8 komanda dairəvi sistemdə (hər komanda hər biri ilə bir dəfə) oyun keçirir. Cəmi neçə oyun olacaq?", "28", ["56", "64", "16", "36"]),
])
K_ADV = mcqs([
    ("Ehtimalı 1/2 olan hadisə 3 dəfə müstəqil təkrarlanır. Ən azı bir dəfə baş verməsi ehtimalı nədir?", "7/8", ["3/4", "1/2", "3/8", "1/8"]),
    ("Bir testdə xəstəliyi olanların 99%-i müsbət nəticə alır, sağlamların 1%-i də müsbət alır. Əhalinin 1%-i xəstədir. Müsbət nəticə alan şəxsin həqiqətən xəstə olma ehtimalı nədir?", "50%", ["99%", "1%", "90%", "98%"]),
    ("Bir şirkətin gəliri 3 il ərzində hər il 10% artıb. Ümumi artım neçə faizdir?", "33.1%", ["30%", "33%", "31%", "13.31%"]),
    ("Sinifdə 23 şagird var. Ən azı iki nəfərin ad gününün eyni gündə olması ehtimalı təxminən nə qədərdir?", "50%-dən bir qədər çox", ["təxminən 6%", "təxminən 23%", "təxminən 1%", "təxminən 99%"]),
    ("Bir işi 6 fəhlə 10 günə görür. İşə 4 gün sonra əlavə 4 fəhlə qoşulsa (hamının məhsuldarlığı eynidir), iş cəmi neçə günə bitər?", "7.6", ["8", "6", "7", "9"]),
])

BEGIN_C = [("pct", b_percent), ("avg", b_average), ("spd", b_speed), ("rat", b_ratio), ("time", b_time), ("tab", b_table)] + K_BEGIN
BEGIN_O = [("pct", tpl(b_percent, closed=False)), ("avg", tpl(b_average, closed=False)), ("spd", tpl(b_speed, closed=False)),
           ("rat", tpl(b_ratio, closed=False)), ("time", tpl(b_time, closed=False)), ("tab", tpl(b_table, closed=False))]
MID_C = [("succ", m_successive), ("work", m_work), ("mix", m_mixture), ("age", m_ages), ("venn", m_venn), ("comb", m_comb), ("clock", m_clock),
         ("grow", m_growth_table)] + K_MID
MID_O = [("succ", tpl(m_successive, closed=False)), ("work", tpl(m_work, closed=False)), ("mix", tpl(m_mixture, closed=False)), ("age", tpl(m_ages, closed=False)),
         ("venn", tpl(m_venn, closed=False)), ("comb", tpl(m_comb, closed=False)), ("grow", tpl(m_growth_table, closed=False))]
ADV_C = [("v3", a_venn3), ("meet", a_meeting), ("prob", a_prob), ("comm", a_committee), ("comp", a_compound), ("opt", a_optimize), ("sch", a_schedule)] + K_ADV
ADV_O = [("v3", tpl(a_venn3, closed=False)), ("meet", tpl(a_meeting, closed=False)), ("prob", tpl(a_prob, closed=False)), ("comm", tpl(a_committee, closed=False)),
         ("comp", tpl(a_compound, closed=False)), ("opt", tpl(a_optimize, closed=False)), ("clock", tpl(m_clock, closed=False))]
LEVELS = {"beginner": (BEGIN_C, BEGIN_O), "intermediate": (MID_C, MID_O), "advanced": (ADV_C, ADV_O)}


# ======================= 2-ci dəst =======================
K2_BEGIN = mcqs([
    ("Bir dəftər 3 manat, bir qələm 2 manatdır. 4 dəftər və 5 qələm neçə manatdır?", "22", ["20", "25", "14", "23"]),
    ("1 saat 45 dəqiqə neçə dəqiqədir?", "105", ["145", "95", "115", "100"]),
    ("Bir sinifdə 12 oğlan və 18 qız var. Qızlar sinfin neçə faizini təşkil edir?", "60%", ["40%", "18%", "66%", "50%"]),
    ("Ardıcıl iki cüt ədədin cəmi 46-dır. Kiçiyi neçədir?", "22", ["23", "24", "20", "21"]),
    ("Bir velosipedçi saatda 15 km gedir. 45 km yolu neçə saata gedər?", "3", ["2", "4", "30", "2.5"]),
    ("Bir əşya 25% endirimlə 60 manata satılır. Endirim neçə manatdır?", "20", ["15", "25", "45", "80"]),
], tid="k2")
K2_MID = mcqs([
    ("Bir hovuzu bir kran 6 saata doldurur, digər kran isə 12 saata boşaldır. Hər ikisi açıq olsa, boş hovuz neçə saata dolar?", "12", ["6", "18", "4", "9"]),
    ("Bir şəhərin əhalisi hər il 10% artır. İndi 100 000 nəfərdirsə, 2 ildən sonra neçə nəfər olacaq?", "121000", ["120000", "110000", "122000", "121100"]),
    ("Atanın yaşı oğlunun yaşının 3 mislidir, ikisinin yaşları cəmi 48-dir. Oğul neçə yaşındadır?", "12", ["16", "36", "14", "10"]),
    ("Bir qatar 300 m uzunluğunda körpünü 200 m uzunluğu ilə 25 saniyəyə tam keçir. Qatarın sürəti neçə m/s-dir?", "20", ["12", "8", "25", "15"]),
    ("5 nəfər bir-biri ilə bir dəfə əl sıxır. Cəmi neçə əl sıxma olur?", "10", ["20", "25", "5", "15"]),
    ("Bir mağaza məhsulu 20% qazancla 360 manata satır. Məhsulun maya dəyəri neçə manatdır?", "300", ["288", "340", "320", "432"]),
], tid="k2")
K2_ADV = mcqs([
    ("İki zər atılır. Ən azı birində 6 düşməsi ehtimalı nədir?", "11/36", ["1/6", "1/3", "1/36", "12/36"]),
    ("Bir şirkətdə işçilərin 60%-i qadındır. Qadınların 25%-i, kişilərin 50%-i menecerdir. Menecerlərin neçə faizi qadındır?", "42.86% (3/7)", ["25%", "60%", "50%", "37.5%"]),
    ("4 nəfər dairəvi masa ətrafında neçə müxtəlif üsulla oturar (yalnız qarşılıqlı yerləşmə nəzərə alınır)?", "6", ["24", "12", "4", "8"]),
    ("Bir məhsulun qiyməti 2 dəfə ardıcıl 20% endirildi. Ümumi endirim neçə faizdir?", "36%", ["40%", "38%", "32%", "44%"]),
    ("A işi 10 günə, B 15 günə görür. A 4 gün işləyib çıxır, qalanını B bitirir. B neçə gün işləyər?", "9", ["6", "11", "10", "5"]),
    ("Siniflərin orta balı: A sinfi (20 şagird) — 70, B sinfi (30 şagird) — 80. Ümumi orta bal neçədir?", "76", ["75", "74", "78", "77"]),
], tid="k2")
LEVELS2 = {"beginner": (BEGIN_C + K2_BEGIN, BEGIN_O), "intermediate": (MID_C + K2_MID, MID_O), "advanced": (ADV_C + K2_ADV, ADV_O)}
