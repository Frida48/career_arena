"""Excel: düsturlar LibreOffice Calc ilə real hesablanır (vərəqdə verilən cədvəl + düstur). Düsturun kopyalanması
(nisbi/mütləq istinadlar) qaydaya görə hesablanır. Yalnız Excel və Calc-da eyni işləyən standart funksiyalar istifadə olunur."""
import re

from skcore import Bad, mcqs

L = "excel"
NAMES = ["Ali", "Leyla", "Murad", "Aysel", "Kamran", "Nigar", "Elvin", "Sevda"]
DEPTS = ["IT", "HR", "Satış"]
ASK = "Düsturun nəticəsi nədir?"


def col(i):
    return "ABCDEFGH"[i]


def grid(cells):
    """cells: {"A1": v} -> mətn cədvəli"""
    rows = sorted({int(re.sub(r"[A-Z]", "", a)) for a in cells})
    cols = sorted({re.sub(r"\d", "", a) for a in cells})
    w = {c: max([len(c)] + [len(str(cells.get(f"{c}{r}", ""))) for r in rows]) for c in cols}
    head = "   | " + " | ".join(c.ljust(w[c]) for c in cols)
    lines = [head] + [f"{r:<2} | " + " | ".join(str(cells.get(f"{c}{r}", "")).ljust(w[c]) for c in cols) for r in rows]
    return "\n".join(l.rstrip() for l in lines)


def out(cells, formula, muts=(), extra=(), why="", ask=ASK):
    code = grid(cells) + f"\n\nBoş xanaya yazılan düstur:\n{formula}"
    return dict(kind="out", lang=L, code=code, run=dict(cells=cells, formula=formula), muts=[dict(cells=cells, formula=m) for m in muts],
                extra=list(extra), why=why, ask=ask)


def fill(cells, formula, cands, why="", ask="Düsturun nəticəsi «{out}» olması üçün ___ yerinə nə yazılmalıdır?"):
    code = grid(cells) + f"\n\nBoş xanaya yazılan düstur:\n{formula}"
    return dict(kind="fill", lang=L, code=code, run=dict(cells=cells, formula=formula), cands=list(cands), why=why, ask=ask)


def table(r, n=6, with_dept=True):
    names = r.sample(NAMES, n)
    cells = {"A1": "Ad", "B1": "Bal"}
    if with_dept:
        cells["C1"] = "Şöbə"
    for i, nm in enumerate(names, 2):
        cells[f"A{i}"] = nm
        cells[f"B{i}"] = r.randint(40, 100)
        if with_dept:
            cells[f"C{i}"] = r.choice(DEPTS)
    return cells, n + 1


def nums(r, n=5, lo=1, hi=50):
    cells = {}
    for i in range(1, n + 1):
        cells[f"A{i}"] = r.randint(lo, hi)
    return cells


# ---------------- istinadın kopyalanması ----------------
REF = re.compile(r"(\$?)([A-Z])(\$?)(\d+)")


def shift(formula, dr, dc):
    def rep(m):
        cabs, c, rabs, rr = m.group(1), m.group(2), m.group(3), int(m.group(4))
        nc = c if cabs else chr(ord(c) + dc)
        nr = rr if rabs else rr + dr
        if nr < 1 or not ("A" <= nc <= "Z"):
            raise Bad
        return f"{cabs}{nc}{rabs}{nr}"
    return REF.sub(rep, formula)


def copy_q(r, level, closed=True):
    forms = {0: ["=A1*2", "=A1+B1", "=SUM(A1:A3)", "=B2-A2"], 1: ["=A1*$B$1", "=$A1+B$1", "=SUM($A$1:A3)", "=A2/$C$2"],
             2: ["=$A1*B$1", "=SUM($A1:$A3)*C$1", "=A$2+$B3", "=INDEX($A$1:$C$5,ROW(),2)"]}[level]
    f = r.choice(forms[:3])
    src = r.choice(["C3", "D4", "C2", "E5"])
    dr, dc = r.randint(-1, 3), r.randint(-1, 2)
    if dr == 0 and dc == 0:
        raise Bad
    dst = f"{chr(ord(src[0]) + dc)}{int(src[1:]) + dr}"
    ans = shift(f, dr, dc)
    t = f"{src} xanasında {f} düsturu var. Bu xana {dst} xanasına kopyalanarsa, {dst}-dəki düstur necə olacaq?"
    wrong = [f, shift(f, dc, dr) if True else f]
    try:
        wrong.append(shift(f.replace("$", ""), dr, dc))
    except Bad:
        pass
    try:
        wrong.append(shift(f, dr + 1, dc))
        wrong.append(shift(f, dr, dc + 1))
    except Bad:
        pass
    why = "Nisbi istinadlar kopyalanma məsafəsi qədər sürüşür; $ işarəli sütun və ya sətir dəyişmir."
    if closed:
        d = [w for w in dict.fromkeys(wrong) if w != ans]
        if len(d) < 4:
            raise Bad
        return dict(kind="mcq", t=t, a=ans, d=d[:4], why=why, code=None)
    return dict(kind="open", t=t + " (bərabərlik işarəsi ilə, boşluqsuz yazın)", ans=ans, why=why, code=None)


# ======================= BAŞLANĞIC =======================
def b_basic(r):
    c = nums(r, 5)
    fn = r.choice(["SUM", "MAX", "MIN", "AVERAGE"])
    k = r.randint(2, 5)
    f = f"={fn}(A1:A{k})"
    muts = [f"={g}(A1:A{k})" for g in ["SUM", "MAX", "MIN", "AVERAGE"] if g != fn] + [f"={fn}(A1:A5)" if k != 5 else f"={fn}(A1:A4)"]
    return out(c, f, muts)


def b_precedence(r):
    c = nums(r, 3, 1, 9)
    f = r.choice(["=A1+A2*A3", "=(A1+A2)*A3", "=A1-A2/A2+A3", "=A1^2-A2"])
    muts = ["=A1+A2*A3", "=(A1+A2)*A3", "=A1*A2+A3", "=A1+A2+A3"]
    return out(c, f, [m for m in muts if m != f], why="Əvvəlcə ^, sonra * və /, sonra + və − hesablanır.")


def b_count(r):
    c = {"A1": r.randint(1, 9), "A2": "mətn", "A3": r.randint(1, 9), "A4": "", "A5": r.randint(1, 9), "A6": "ok"}
    for k in list(c):
        if r.random() < 0.3 and k not in ("A1",):
            c[k] = r.choice([r.randint(1, 9), "x"])
    c = {k: v for k, v in c.items() if v != ""}
    fn = r.choice(["COUNT", "COUNTA"])
    f = f"={fn}(A1:A6)"
    return out(c, f, [f"={'COUNTA' if fn == 'COUNT' else 'COUNT'}(A1:A6)", "=COUNTBLANK(A1:A6)"], why="COUNT yalnız ədədləri, COUNTA isə boş olmayan bütün xanaları sayır.")


def b_if(r):
    c = {"A1": r.randint(30, 100)}
    t = r.randint(40, 90)
    f = f'=IF(A1>={t},"keçdi","kəsildi")'
    return out(c, f, [f'=IF(A1<{t},"keçdi","kəsildi")'], extra=["keçdi", "kəsildi", "TRUE", "FALSE", "A1"])


def b_text(r):
    w = r.choice(["Bakı", "Excel", "Hesabat", "Gəncə", "Satış"])
    c = {"A1": w, "B1": r.choice(["2025", "Ali", "IT"])}
    k = r.randint(0, 2)
    f = ['=A1&"-"&B1', "=LEN(A1)+LEN(B1)", "=UPPER(A1)"][k]
    return out(c, f, ["=A1&B1", '=B1&"-"&A1', "=LEN(A1)"])


def b_round(r):
    v = round(r.uniform(1, 100), 3)
    d = r.choice([0, 1, 2])
    c = {"A1": v}
    f = f"=ROUND(A1,{d})"
    muts = [f"=ROUNDUP(A1,{d})", f"=ROUNDDOWN(A1,{d})", f"=ROUND(A1,{(d + 1) % 3})", f"=INT(A1)"]
    return out(c, f, muts, why="ROUND riyazi qaydaya görə yuvarlaqlaşdırır; ROUNDUP həmişə yuxarı, ROUNDDOWN həmişə aşağı.")


def bf_fn(r):
    c = nums(r, 5)
    vals = [c[f"A{i}"] for i in range(1, 6)]
    if len({sum(vals), max(vals), min(vals), len(vals)}) < 4:
        raise Bad
    fn = r.choice(["SUM", "MAX", "MIN", "COUNT"])
    return fill(c, "=___(A1:A5)", [fn] + [x for x in ["SUM", "MAX", "MIN", "COUNT", "AVERAGE"] if x != fn],
                ask="Düsturun nəticəsi «{out}» olması üçün ___ yerinə hansı funksiya yazılmalıdır?")


# ======================= ORTA =======================
def m_countif(r):
    c, last = table(r)
    t = r.randint(50, 90)
    k = r.randint(0, 2)
    d = r.choice(DEPTS)
    f = [f'=COUNTIF(B2:B{last},">={t}")', f'=SUMIF(C2:C{last},"{d}",B2:B{last})', f'=COUNTIF(C2:C{last},"{d}")'][k]
    muts = [f'=COUNTIF(B2:B{last},">{t}")', f'=COUNTIF(B2:B{last},"<{t}")', f'=SUMIF(C2:C{last},"<>{d}",B2:B{last})', f'=COUNTIF(C2:C{last},"<>{d}")']
    return out(c, f, [m for m in muts if m != f])


def m_vlookup(r):
    c, last = table(r)
    nm = c[f"A{r.randint(2, last)}"]
    col_ = r.choice([2, 3])
    f = f'=VLOOKUP("{nm}",A2:C{last},{col_},FALSE)'
    muts = [f'=VLOOKUP("{nm}",A2:C{last},{5 - col_},FALSE)']
    return out(c, f, muts, why="VLOOKUP birinci sütunda axtarır və tapdığı sətirdən göstərilən nömrəli sütunun dəyərini qaytarır.")


def m_nested_if(r):
    v = r.randint(30, 100)
    c = {"A1": v}
    f = '=IF(A1>=90,"A",IF(A1>=75,"B",IF(A1>=60,"C","F")))'
    return out(c, f, extra=["A", "B", "C", "F", "FALSE"])


def m_andor(r):
    c = {"A1": r.randint(1, 100), "B1": r.randint(1, 100)}
    k = r.randint(0, 1)
    f = ['=IF(AND(A1>50,B1>50),"hər ikisi","yox")', '=IF(OR(A1>80,B1>80),"biri","heç biri")'][k]
    return out(c, f, extra=["hər ikisi", "yox", "biri", "heç biri", "TRUE", "FALSE"])


def m_textfn(r):
    w = r.choice(["AZ-1990-Bakı", "KOD-2025-X7", "Satış_2024_Q3", "Ali.Məmmədov"])
    c = {"A1": w}
    k = r.randint(0, 3)
    n = r.randint(2, 4)
    f = [f"=LEFT(A1,{n})", f"=RIGHT(A1,{n})", f"=MID(A1,{n},3)", '=FIND("-",A1&"-")'][k]
    muts = [f"=LEFT(A1,{n + 1})", f"=RIGHT(A1,{n + 1})", f"=MID(A1,{n + 1},3)", f"=MID(A1,{n},2)"]
    return out(c, f, [m for m in muts if m != f], why="MID(mətn, başlanğıc, say) — 1-dən sayılan mövqedən başlayaraq «say» qədər simvol.")


def m_iferror(r):
    c = {"A1": r.randint(1, 20), "A2": r.choice([0, r.randint(1, 5)])}
    f = '=IFERROR(A1/A2,"bölmə xətası")'
    return out(c, f, extra=["bölmə xətası", "#DIV/0!", "0", str(c["A1"])])


def m_mod_int(r):
    c = {"A1": r.randint(20, 200), "A2": r.randint(3, 12)}
    k = r.randint(0, 1)
    f = ["=MOD(A1,A2)", "=INT(A1/A2)"][k]
    return out(c, f, ["=INT(A1/A2)" if k == 0 else "=MOD(A1,A2)", "=ROUND(A1/A2,0)"])


def mf_rng(r):
    c, last = table(r, with_dept=False)
    k = r.randint(3, last)
    return fill(c, "=SUM(___)", [f"B2:B{k}", f"B2:B{k - 1}" if k > 3 else f"B3:B{last}", f"B3:B{k}", f"B2:B{last}", f"A2:A{k}"],
                ask="Düsturun nəticəsi «{out}» olması üçün ___ yerinə hansı diapazon yazılmalıdır?")


# ======================= İRƏLİ =======================
def a_index_match(r):
    c, last = table(r)
    nm = c[f"A{r.randint(2, last)}"]
    k = r.randint(0, 1)
    if k == 0:
        f = f'=INDEX(C2:C{last},MATCH("{nm}",A2:A{last},0))'
    else:
        mx = f"MAX(B2:B{last})"
        f = f"=INDEX(A2:A{last},MATCH({mx},B2:B{last},0))"
    return out(c, f, why="MATCH mövqeyi tapır, INDEX həmin mövqedəki dəyəri qaytarır; MATCH(...,0) dəqiq uyğunluqdur və ilk tapılanı götürür.")


def a_sumifs(r):
    c, last = table(r, n=8)
    d = r.choice(DEPTS)
    t = r.randint(50, 85)
    k = r.randint(0, 2)
    f = [f'=SUMIFS(B2:B{last},C2:C{last},"{d}",B2:B{last},">{t}")', f'=COUNTIFS(C2:C{last},"{d}",B2:B{last},"<={t}")',
         f'=AVERAGEIFS(B2:B{last},C2:C{last},"<>{d}")'][k]
    return out(c, f, why="*IFS funksiyaları bütün şərtləri birlikdə (VƏ) yoxlayır.")


def a_sumproduct(r):
    c = {"A1": "Say", "B1": "Qiymət"}
    for i in range(2, 6):
        c[f"A{i}"] = r.randint(1, 9)
        c[f"B{i}"] = r.randint(2, 20)
    k = r.randint(0, 1)
    f = ["=SUMPRODUCT(A2:A5,B2:B5)", "=SUMPRODUCT((A2:A5>4)*B2:B5)"][k]
    return out(c, f, ["=SUM(A2:A5)*SUM(B2:B5)", "=SUM(A2:A5)+SUM(B2:B5)", "=SUMPRODUCT(A2:A5,A2:A5)"], why="SUMPRODUCT uyğun elementlərin hasillərini toplayır; (şərt)*diapazon şərtli cəm verir.")


def a_vlookup_approx(r):
    lim = sorted(r.sample(range(0, 100, 10), 4))
    lim[0] = 0
    grades = ["F", "C", "B", "A"]
    c = {"A1": "Hədd", "B1": "Qiymət"}
    for i, (l, g) in enumerate(zip(lim, grades), 2):
        c[f"A{i}"] = l
        c[f"B{i}"] = g
    v = r.randint(0, 100)
    c["D1"] = v
    f = "=VLOOKUP(D1,A2:B5,2,TRUE)"
    return out(c, f, ["=VLOOKUP(D1,A2:B5,2,FALSE)"], extra=grades, why="Təxmini uyğunluq (TRUE) çeşidlənmiş sütunda axtarılan dəyərdən kiçik və ya bərabər ən böyük dəyəri tapır.")


def a_large(r):
    c = nums(r, 7, 1, 99)
    k = r.randint(2, 3)
    fn = r.choice(["LARGE", "SMALL"])
    f = f"={fn}(A1:A7,{k})"
    return out(c, f, [f"={'SMALL' if fn == 'LARGE' else 'LARGE'}(A1:A7,{k})", f"={fn}(A1:A7,{k + 1})", f"={fn}(A1:A7,{k - 1})"])


def a_rank(r):
    c = nums(r, 6, 1, 20)
    i = r.randint(1, 6)
    o = r.choice([0, 1])
    f = f"=RANK(A{i},A1:A6,{o})"
    return out(c, f, [f"=RANK(A{i},A1:A6,{1 - o})"], why="RANK: 0 — azalan sıra (ən böyük 1-ci), 1 — artan sıra; bərabər dəyərlər eyni yeri tutur.")


def a_countblank(r):
    c = {}
    for i in range(1, 9):
        if r.random() < 0.6:
            c[f"A{i}"] = r.choice([r.randint(0, 9), "x", 0])
    if len(c) < 3:
        raise Bad
    k = r.randint(0, 1)
    f = ["=COUNTBLANK(A1:A8)", '=COUNTIF(A1:A8,"<>0")-COUNTBLANK(A1:A8)'][k]
    return out(c, f)


def af_fn(r):
    c, last = table(r)
    d = r.choice(DEPTS)
    return fill(c, f'=___(C2:C{last},"{d}",B2:B{last})', ["SUMIF", "COUNTIF", "AVERAGEIF", "VLOOKUP", "MATCH"],
                ask="Düsturun nəticəsi «{out}» olması üçün ___ yerinə hansı funksiya yazılmalıdır?")


def tpl(f, **kw):
    return lambda r: f(r, **kw)


BEGIN_C = [("basic", b_basic), ("prec", b_precedence), ("cnt", b_count), ("if", b_if), ("text", b_text), ("round", b_round), ("copy", tpl(copy_q, level=0)), ("ffn", bf_fn)]
BEGIN_O = [("basic", b_basic), ("prec", b_precedence), ("cnt", b_count), ("text", b_text), ("round", b_round), ("copy", tpl(copy_q, level=0, closed=False))]
MID_C = [("cif", m_countif), ("vl", m_vlookup), ("nif", m_nested_if), ("ao", m_andor), ("txt", m_textfn), ("ie", m_iferror), ("mod", m_mod_int),
         ("copy", tpl(copy_q, level=1)), ("frng", mf_rng)]
MID_O = [("cif", m_countif), ("vl", m_vlookup), ("txt", m_textfn), ("mod", m_mod_int), ("copy", tpl(copy_q, level=1, closed=False)), ("nif", m_nested_if)]
ADV_C = [("im", a_index_match), ("ifs", a_sumifs), ("sp", a_sumproduct), ("vla", a_vlookup_approx), ("lg", a_large), ("rank", a_rank), ("cb", a_countblank),
         ("copy", tpl(copy_q, level=2)), ("ffn", af_fn)]
ADV_O = [("im", a_index_match), ("ifs", a_sumifs), ("sp", a_sumproduct), ("vla", a_vlookup_approx), ("lg", a_large), ("rank", a_rank), ("copy", tpl(copy_q, level=2, closed=False))]

K_BEGIN = mcqs([
    ("Excel-də düstur hansı simvolla başlayır?", "=", ["+", "#", "@", "$"]),
    ("A1-dən A10-a qədər xanaların cəmini hesablayan düstur hansıdır?", "=SUM(A1:A10)", ["=SUM(A1-A10)", "=SUM(A1;A10)", "=ADD(A1:A10)", "=TOTAL(A1:A10)"]),
    ("Xananın ünvanı B3 nəyi göstərir?", "B sütunu, 3-cü sətir", ["3-cü sütun, B sətri", "B vərəqi, 3-cü xana", "2-ci sütun, 2-ci sətir", "B diapazonu"]),
    ("Orta qiyməti hesablayan funksiya hansıdır?", "AVERAGE", ["MEAN", "AVG", "MEDIAN", "MID"]),
    ("Mütləq istinad necə yazılır?", "$A$1", ["A1", "#A#1", "&A&1", "A$1$"]),
    ("Sıfıra bölmədə Excel hansı xətanı göstərir?", "#DIV/0!", ["#N/A", "#VALUE!", "#REF!", "#NAME?"]),
    ("Funksiya adı səhv yazılanda (məs. =SUMM(A1:A3)) hansı xəta yaranır?", "#NAME?", ["#VALUE!", "#DIV/0!", "#N/A", "#NULL!"]),
    ("Sətirlər Excel-də necə işarələnir?", "rəqəmlərlə (1, 2, 3, ...)", ["hərflərlə (A, B, C, ...)", "rum rəqəmləri ilə", "rənglərlə", "işarələnmir"]),
])
K_MID = mcqs([
    ("VLOOKUP-un son arqumenti FALSE olduqda nə baş verir?", "dəqiq uyğunluq axtarılır", ["təxmini uyğunluq axtarılır", "nəticə tərsinə çevrilir", "axtarış sağdan sola aparılır", "xəta qaytarılır"]),
    ("VLOOKUP dəyəri tapmayanda hansı xətanı qaytarır?", "#N/A", ["#VALUE!", "#REF!", "#DIV/0!", "#NUM!"]),
    ("Pivot cədvəl (PivotTable) nə üçün istifadə olunur?", "böyük məlumatı qruplaşdırıb ümumiləşdirmək üçün", ["şəkil əlavə etmək üçün", "makro yazmaq üçün", "faylı şifrələmək üçün", "xanaları birləşdirmək üçün"]),
    ("Şərti formatlaşdırma (Conditional Formatting) nə edir?", "şərtə uyğun xanaların görünüşünü avtomatik dəyişir", ["düsturları silir", "məlumatı çeşidləyir", "faylı qoruyur", "qrafik yaradır"]),
    ("Filtr (Filter) nə edir?", "şərtə uyğun olmayan sətirləri müvəqqəti gizlədir", ["sətirləri silir", "məlumatı başqa vərəqə köçürür", "sütunları birləşdirir", "düsturları hesablayır"]),
    ("A$1 istinadında nə sabitdir?", "sətir (1)", ["sütun (A)", "həm sütun, həm sətir", "heç biri", "vərəq"]),
    ("Məlumatın doğruluğunu (Data Validation) nə təmin edir?", "xanaya yalnız müəyyən şərtə uyğun dəyər daxil edilməsini", ["xananın rəngini", "faylın şifrəsini", "düsturun sürətini", "qrafikin növünü"]),
    ("Freeze Panes (Panelləri dondur) nə edir?", "sürüşdürərkən seçilmiş sətir/sütunları ekranda sabit saxlayır", ["xanaları redaktədən qoruyur", "faylı yalnız oxumaq üçün açır", "düsturları dəyərlərə çevirir", "vərəqi gizlədir"]),
])
K_ADV = mcqs([
    ("XLOOKUP-un VLOOKUP-dan üstünlüyü nədir?", "istənilən istiqamətdə (sola da) axtara bilir və defolt olaraq dəqiq uyğunluq istifadə edir", ["yalnız ədədlərlə işləyir", "daha köhnə versiyalarda var", "çoxlu vərəqi silir", "fərqi yoxdur"]),
    ("#REF! xətası nə vaxt yaranır?", "düsturun istinad etdiyi xana silinəndə və ya etibarsız istinad olanda", ["mətn ədədə bölünəndə", "funksiya adı səhv olanda", "dəyər tapılmayanda", "sıfıra bölmədə"]),
    ("Power Query nə üçün istifadə olunur?", "məlumatı müxtəlif mənbələrdən yükləyib təmizləmək və çevirmək üçün", ["qrafik çəkmək üçün", "makro yazmaq üçün", "e-poçt göndərmək üçün", "vərəqləri qorumaq üçün"]),
    ("Dinamik massiv funksiyası (məs. UNIQUE, FILTER) nəticəni necə qaytarır?", "nəticəni qonşu xanalara avtomatik yayır (spill)", ["yalnız bir xanada", "yeni vərəqdə", "şərhdə", "qrafikdə"]),
    ("Makrolar Excel-də hansı dildə yazılır?", "VBA", ["Python həmişə", "C#", "JavaScript", "SQL"]),
    ("INDEX/MATCH birləşməsinin VLOOKUP-a görə əsas üstünlüyü nədir?", "axtarış sütunu nəticə sütunundan sağda ola bilər və sütun əlavə olunanda düstur pozulmur", ["daha az yazılır", "yalnız mətnlə işləyir", "həmişə təxmini axtarır", "xəta qaytarmır"]),
    ("Named Range (adlandırılmış diapazon) nə verir?", "diapazona ad verib düsturlarda həmin adı istifadə etməyə imkan", ["diapazonu gizlətməyə", "diapazonu şifrələməyə", "diapazonu silməyə", "diapazonu çeşidləməyə"]),
    ("Goal Seek (Məqsəd axtarışı) nə edir?", "düsturun istənilən nəticəni verməsi üçün giriş dəyərini tapır", ["xətaları tapır", "dublikatları silir", "məlumatı çeşidləyir", "qrafik qurur"]),
])
BEGIN_C += K_BEGIN
MID_C += K_MID
ADV_C += K_ADV
LEVELS = {"beginner": (BEGIN_C, BEGIN_O), "intermediate": (MID_C, MID_O), "advanced": (ADV_C, ADV_O)}
