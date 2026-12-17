"""CSS: hesablanan suallar (spesifiklik, kaskad, qutu modeli, em/rem, flex-grow, grid fr, calc, margin birləşməsi,
media sorğuları, rəng kodları, qısa yazılış) və bilik sualları. Hər hesablama CSS spesifikasiyasının qaydaları ilə aparılır."""
from fractions import Fraction

from skcore import Bad, mcqs, opens

L = "css"
COLORS = ["red", "blue", "green", "orange", "purple", "gray", "black", "teal"]


def mcq(t, a, d, code=None, why=""):
    d = [x for x in dict.fromkeys(d) if x != a]
    if len(d) < 4:
        raise Bad
    return dict(kind="mcq", t=t, a=a, d=d[:4], code=code, lang=L, why=why)


def op(t, ans, code=None, why=""):
    return dict(kind="open", t=t, ans=str(ans), code=code, lang=L, why=why)


def near(v, lo=0, step=1):
    return [str(x) for x in [v + step, v - step, v + 2 * step, v - 2 * step, v + 3 * step] if x >= lo and x != v]


def px(v):
    v = Fraction(v)
    if v.denominator == 1:
        return f"{v.numerator}px"
    f = float(v)
    if abs(f * 100 - round(f * 100)) > 1e-9:
        raise Bad
    return f"{f:g}px"


# ---------------- spesifiklik ----------------
PARTS = {"id": ["#menu", "#esas", "#logo", "#form"], "cls": [".aktiv", ".kart", ".btn", ".menu", ".qutu"],
         "attr": ['[type="text"]', "[disabled]", '[href^="https"]'], "pc": [":hover", ":first-child", ":focus", ":nth-child(2)"],
         "el": ["div", "p", "a", "li", "ul", "nav", "span", "input"], "pe": ["::before", "::after", "::first-line"]}


def _compound(r, adv=False):
    """Bir mürəkkəb selektor və onun (a, b, c) spesifikliyi."""
    a = b = c = 0
    s = ""
    if r.random() < 0.6:
        s += r.choice(PARTS["el"]); c += 1
    for _ in range(r.choice([0, 0, 1])):
        s += r.choice(PARTS["id"]); a += 1
    for _ in range(r.choice([0, 1, 1, 2])):
        s += r.choice(PARTS["cls"]); b += 1
    if r.random() < 0.25:
        s += r.choice(PARTS["attr"]); b += 1
    if r.random() < 0.25:
        s += r.choice(PARTS["pc"]); b += 1
    if adv and r.random() < 0.35:
        kind = r.choice(["not", "is", "where"])
        inner = r.choice(PARTS["cls"] + PARTS["id"] + PARTS["el"])
        ia, ib, ic = (1, 0, 0) if inner.startswith("#") else (0, 1, 0) if inner.startswith(".") else (0, 0, 1)
        s += f":{kind}({inner})"
        if kind != "where":
            a, b, c = a + ia, b + ib, c + ic
    if not s:
        s = r.choice(PARTS["el"]); c += 1
    return s, (a, b, c)


def _selector(r, n_max=3, adv=False):
    n = r.randint(1, n_max)
    parts, spec = [], (0, 0, 0)
    for _ in range(n):
        s, sp = _compound(r, adv)
        parts.append(s)
        spec = tuple(x + y for x, y in zip(spec, sp))
    sel = r.choice([" ", " > "]).join(parts)
    if adv and r.random() < 0.2:
        sel += r.choice(PARTS["pe"])
        spec = (spec[0], spec[1], spec[2] + 1)
    return sel, spec


def c_spec_max(r, n_max=2, adv=False):
    sels = {}
    tries = 0
    while len(sels) < 5 and tries < 200:
        tries += 1
        s, sp = _selector(r, n_max, adv)
        if sp not in sels.values() and s not in sels:
            sels[s] = sp
    if len(sels) < 5:
        raise Bad
    best = max(sels, key=lambda k: sels[k])
    return mcq("Hansı selektorun spesifikliyi ən yüksəkdir?", best, [s for s in sels if s != best], None,
               "Spesifiklik (a, b, c) kimi müqayisə olunur: a — id-lər, b — siniflər, atributlar, psevdo-siniflər, c — element və psevdo-elementlər. :where() 0 verir, :is() və :not() arqumentinin spesifikliyini alır.")


def c_spec_open(r, n_max=3, adv=False):
    s, sp = _selector(r, n_max, adv)
    if sum(sp) < 2:
        raise Bad
    return op(f"Selektorun spesifikliyini a-b-c formatında yazın (a — id-lər, b — siniflər/atributlar/psevdo-siniflər, c — elementlər/psevdo-elementlər). Məsələn: 0-1-2", f"{sp[0]}-{sp[1]}-{sp[2]}",
              s, "Hər hissə ayrıca sayılır; :where() 0 verir, :is() və :not() arqumentinin spesifikliyini alır.")


# ---------------- kaskad ----------------
HTML_EL = '<div class="box">\n  <p id="msg" class="note big">Salam</p>\n</div>'
MATCH = [("p", (0, 0, 1)), (".note", (0, 1, 0)), (".big", (0, 1, 0)), ("#msg", (1, 0, 0)), ("div p", (0, 0, 2)), (".box .note", (0, 2, 0)),
         ("p.note", (0, 1, 1)), ("p.note.big", (0, 2, 1)), ("div > p", (0, 0, 2)), ("#msg.note", (1, 1, 0)), (".box > #msg", (1, 1, 0)),
         (".box p.big", (0, 2, 1)), ("div.box p", (0, 1, 2)), ("[class~=\"note\"]", (0, 1, 0))]
NOMATCH = ["span", ".box > .small", "p.small", "#box", "div.note", "p .note", ".big .note", "section p"]


def c_cascade(r, important=False):
    k = r.randint(3, 4)
    rules = []
    used = set()
    for i in range(k):
        if r.random() < 0.2:
            sel, sp, m = r.choice(NOMATCH), None, False
        else:
            sel, sp = r.choice(MATCH)
            m = True
        if sel in used:
            raise Bad
        used.add(sel)
        imp = important and r.random() < 0.3
        rules.append((sel, sp, m, COLORS[i], imp))
    matching = [(i, rl) for i, rl in enumerate(rules) if rl[2]]
    if not matching:
        raise Bad
    win = max(matching, key=lambda t: (t[1][4], t[1][1], t[0]))[1]
    css = "\n".join(f"{sel} {{ color: {col}{' !important' if imp else ''}; }}" for sel, sp, m, col, imp in rules)
    code = "/* HTML:\n" + HTML_EL + "\n*/\n\n" + css
    return mcq("«Salam» mətni hansı rəngdə görünəcək?", win[3], [c for c in COLORS[:k] if c != win[3]] + COLORS[k:k + 3], code,
               "Əvvəlcə !important, sonra spesifiklik, bərabər olduqda isə sonra yazılan qayda qalib gəlir. Elementə uyğun gəlməyən selektorlar nəzərə alınmır.")


# ---------------- qutu modeli ----------------
def c_box(r, border_box=False, closed=True):
    w = r.choice(range(100, 401, 20))
    p = r.choice([5, 8, 10, 12, 15, 20])
    b = r.choice([1, 2, 3, 4, 5])
    m = r.choice([0, 10, 20])
    bs = "border-box" if border_box else "content-box"
    code = f".kart {{\n  box-sizing: {bs};\n  width: {w}px;\n  padding: {p}px;\n  border: {b}px solid black;\n  margin: {m}px;\n}}"
    k = r.randint(0, 1)
    if border_box:
        if k == 0:
            t, v = "Elementin məzmun (content) sahəsinin eni neçə pikseldir?", w - 2 * p - 2 * b
            wrong = [w, w - 2 * p, w - 2 * b, w - 2 * p - 2 * b - 2 * m, w - p - b]
        else:
            t, v = "Elementin ekranda tutduğu ümumi en (margin daxil) neçə pikseldir?", w + 2 * m
            wrong = [w, w + 2 * p + 2 * b + 2 * m, w + m, w + 2 * p + 2 * b]
    else:
        if k == 0:
            t, v = "Elementin görünən eni (border daxil, margin xaric) neçə pikseldir?", w + 2 * p + 2 * b
            wrong = [w, w + p + b, w + 2 * p, w + 2 * p + 2 * b + 2 * m, w + 2 * b]
        else:
            t, v = "Elementin ekranda tutduğu ümumi en (margin daxil) neçə pikseldir?", w + 2 * p + 2 * b + 2 * m
            wrong = [w + 2 * p + 2 * b, w + 2 * m, w + p + b + m, w]
    if v <= 0:
        raise Bad
    why = "content-box-da width yalnız məzmunun enidir; border-box-da isə width padding və border-i də əhatə edir."
    return mcq(t, f"{v}", [str(x) for x in wrong], code, why) if closed else op(t + " (yalnız ədədi yazın)", v, code, why)


def c_margin_short(r, closed=True):
    n = r.randint(2, 4)
    vals = r.sample([0, 5, 10, 15, 20, 25, 30, 40], n)
    side = r.choice(["top", "right", "bottom", "left"])
    full = {2: lambda v: (v[0], v[1], v[0], v[1]), 3: lambda v: (v[0], v[1], v[2], v[1]), 4: lambda v: tuple(v)}[n](vals)
    ans = full[["top", "right", "bottom", "left"].index(side)]
    code = f".blok {{\n  margin: {' '.join(f'{x}px' if x else '0' for x in vals)};\n}}"
    t = f"Elementin margin-{side} dəyəri neçə pikseldir?"
    why = "Qısa yazılış: 2 dəyər — şaquli/üfüqi; 3 dəyər — yuxarı, üfüqi, aşağı; 4 dəyər — yuxarı, sağ, aşağı, sol (saat əqrəbi istiqamətində)."
    if closed:
        wrong = [str(x) for x in vals if x != ans] + [str(x) for x in [ans + 5, ans + 10] if x not in vals]
        return mcq(t, str(ans), wrong, code, why)
    return op(t + " (yalnız ədədi yazın)", ans, code, why)


def c_hex(r, closed=True):
    short = r.random() < 0.4
    if short:
        d = [r.randrange(16) for _ in range(3)]
        code_hex = "#" + "".join("0123456789abcdef"[x] for x in d)
        rgb = [x * 17 for x in d]
    else:
        rgb = [r.randrange(256) for _ in range(3)]
        code_hex = "#" + "".join(f"{x:02x}" for x in rgb)
    ch = r.randrange(3)
    name = ["qırmızı (R)", "yaşıl (G)", "mavi (B)"][ch]
    code = f".nişan {{\n  color: {code_hex};\n}}"
    t = f"Bu rəngin {name} komponentinin onluq dəyəri neçədir (0–255)?"
    ans = rgb[ch]
    why = "Hər iki onaltılıq rəqəm bir kanalı verir; qısa yazılışda (#f80) hər rəqəm ikiləşdirilir (#ff8800)."
    if closed:
        wrong = [rgb[(ch + 1) % 3], rgb[(ch + 2) % 3], ans + 16 if ans + 16 < 256 else ans - 16, (ans % 16) * 16 + ans // 16, ans + 1 if ans < 255 else ans - 1]
        return mcq(t, str(ans), [str(x) for x in wrong], code, why)
    return op(t, ans, code, why)


def c_em(r, closed=True, rem=False):
    root = r.choice([16, 16, 10, 20])
    parent = r.choice([1.25, 1.5, 2, 0.75, 1.125])
    child = r.choice([1.5, 2, 0.5, 1.25, 0.75])
    unit = "rem" if rem else "em"
    if rem:
        v = Fraction(root) * Fraction(str(child))
        why = "rem həmişə kök (html) elementin şrift ölçüsünə nisbətən hesablanır."
    else:
        v = Fraction(root) * Fraction(str(parent)) * Fraction(str(child))
        why = "em valideyn elementin şrift ölçüsünə nisbətən hesablanır; iç-içə em-lər bir-birinə vurulur."
    code = f"html {{ font-size: {root}px; }}\n.valideyn {{ font-size: {parent}em; }}\n.usaq {{ font-size: {child}{unit}; }}\n\n/* <div class=\"valideyn\"><span class=\"usaq\">Mətn</span></div> */"
    t = ".usaq elementinin şrift ölçüsü neçə pikseldir?"
    ans = px(v)
    alt = [Fraction(root) * Fraction(str(child)), Fraction(root) * Fraction(str(parent)) * Fraction(str(child)), Fraction(root) * Fraction(str(parent)),
           Fraction(16) * Fraction(str(child)), Fraction(root) * Fraction(str(child)) + Fraction(root)]
    if closed:
        wrong = []
        for a in alt:
            try:
                wrong.append(px(a))
            except Bad:
                pass
        return mcq(t, ans, wrong, code, why)
    return op(t + " (yalnız ədədi yazın)", ans[:-2], code, why)


def c_media(r):
    w = r.choice([360, 480, 600, 768, 900, 1024, 1280])
    bps = sorted(r.sample([480, 600, 768, 992, 1200], 3))
    rules = [("p", "black", None)]
    for i, bp in enumerate(bps):
        kind = r.choice(["min", "max"])
        rules.append((f"@media ({kind}-width: {bp}px)", COLORS[i], (kind, bp)))
    css = []
    applied = "black"
    for cond, col, mq in rules:
        if mq is None:
            css.append(f"p {{ color: {col}; }}")
            applied = col
        else:
            css.append(f"{cond} {{\n  p {{ color: {col}; }}\n}}")
            kind, bp = mq
            if (kind == "min" and w >= bp) or (kind == "max" and w <= bp):
                applied = col
    code = "\n".join(css)
    return mcq(f"Pəncərənin eni {w}px olanda abzasın rəngi nə olacaq?", applied, ["black"] + COLORS[:3] + ["white"], code,
               "Spesifiklik eyni olduqda, şərti ödənən qaydalardan ən sonra yazılanı tətbiq olunur. min-width: X — en ≥ X, max-width: X — en ≤ X.")


def c_flex(r, closed=True):
    n = r.randint(2, 3)
    basis = [r.choice([50, 80, 100, 120]) for _ in range(n)]
    grow = [r.choice([0, 1, 2, 3]) for _ in range(n)]
    if sum(grow) == 0:
        raise Bad
    gap = r.choice([0, 10, 20])
    W = sum(basis) + gap * (n - 1) + r.choice(range(60, 361, 30))
    free = W - sum(basis) - gap * (n - 1)
    k = r.randrange(n)
    v = Fraction(basis[k]) + Fraction(free * grow[k], sum(grow))
    if v.denominator != 1:
        raise Bad
    items = "\n".join(f".i{i + 1} {{ flex: {grow[i]} 0 {basis[i]}px; }}" for i in range(n))
    code = f".konteyner {{\n  display: flex;\n  width: {W}px;\n  gap: {gap}px;\n}}\n{items}"
    t = f".i{k + 1} elementinin eni neçə piksel olacaq? (padding, border yoxdur)"
    why = "Boş yer = konteyner eni − bazis enlərin cəmi − boşluqlar; bu yer flex-grow nisbətində paylanır."
    ans = int(v)
    if closed:
        eq = Fraction(basis[k]) + Fraction(free, n)
        wrong = [basis[k], basis[k] + free * grow[k], int(eq) if eq.denominator == 1 else ans + 10, ans + gap if gap else ans + 5, ans - 10]
        return mcq(t, str(ans), [str(x) for x in wrong], code, why)
    return op(t + " (yalnız ədədi yazın)", ans, code, why)


def c_grid(r, closed=True):
    fixed = r.choice([100, 150, 200])
    frs = r.sample([1, 2, 3], 2)
    gap = r.choice([10, 20, 30])
    total_fr = sum(frs)
    W = fixed + 2 * gap + total_fr * r.choice(range(40, 161, 20))
    rest = W - fixed - 2 * gap
    k = r.randrange(2)
    v = Fraction(rest * frs[k], total_fr)
    if v.denominator != 1:
        raise Bad
    code = f".setka {{\n  display: grid;\n  width: {W}px;\n  grid-template-columns: {fixed}px {frs[0]}fr {frs[1]}fr;\n  column-gap: {gap}px;\n}}"
    t = ["2-ci", "3-cü"][k] + " sütunun eni neçə pikseldir?"
    why = "fr vahidləri sabit sütunlar və boşluqlar çıxıldıqdan sonra qalan yeri bölüşür."
    ans = int(v)
    if closed:
        wrong = [int(Fraction((W - fixed) * frs[k], total_fr)), int(Fraction(W * frs[k], total_fr + 1)), int(Fraction(rest * frs[1 - k], total_fr)), ans + gap, ans - gap]
        return mcq(t, str(ans), [str(x) for x in wrong], code, why)
    return op(t + " (yalnız ədədi yazın)", ans, code, why)


def c_calc(r, closed=True):
    W = r.choice(range(400, 1201, 100))
    p = r.choice([50, 25, 75, 100])
    a = r.choice([20, 40, 60, 100])
    k = r.choice([2, 3])
    v = Fraction(W * p, 100) - a * k
    if v <= 0 or v.denominator != 1:
        raise Bad
    code = f".valideyn {{ width: {W}px; }}\n.usaq {{ width: calc({p}% - {k} * {a}px); }}"
    t = ".usaq elementinin eni neçə pikseldir?"
    ans = int(v)
    if closed:
        wrong = [int(W * p / 100) - a, W - a * k, int((W - a * k) * p / 100), ans + a, ans - a]
        return mcq(t, str(ans), [str(x) for x in wrong], code, "Faiz valideynin eninə nisbətən hesablanır, sonra çıxma aparılır.")
    return op(t + " (yalnız ədədi yazın)", ans, code)


def c_collapse(r, closed=True):
    a, b = r.sample([10, 15, 20, 25, 30, 40], 2)
    code = f".birinci {{ display: block; margin-bottom: {a}px; }}\n.ikinci {{ display: block; margin-top: {b}px; }}\n\n/* <div class=\"birinci\">A</div>\n   <div class=\"ikinci\">B</div> */"
    t = "İki blok arasındakı şaquli məsafə neçə pikseldir?"
    ans = max(a, b)
    why = "Normal axında qonşu blokların şaquli margin-ləri birləşir (collapse): məsafə ən böyük margin-ə bərabər olur."
    if closed:
        return mcq(t, str(ans), [str(a + b), str(min(a, b)), str(abs(a - b)), str((a + b) // 2)], code, why)
    return op(t + " (yalnız ədədi yazın)", ans, code, why)


def c_percent(r, closed=True):
    W = r.choice(range(400, 1001, 100))
    p = r.choice([50, 25, 80, 60])
    pad = r.choice([10, 20, 30])
    bs = r.choice(["content-box", "border-box"])
    inner = Fraction(W * p, 100) + (2 * pad if bs == "content-box" else 0)
    if inner.denominator != 1:
        raise Bad
    code = f".valideyn {{ width: {W}px; }}\n.usaq {{\n  box-sizing: {bs};\n  width: {p}%;\n  padding: 0 {pad}px;\n}}"
    t = ".usaq elementinin görünən eni (padding daxil) neçə pikseldir?"
    ans = int(inner)
    alt = int(Fraction(W * p, 100)) + (2 * pad if bs == "border-box" else 0)
    if closed:
        return mcq(t, str(ans), [str(alt), str(ans + pad), str(ans - pad), str(W)], code, "box-sizing: border-box olduqda padding enin içinə daxil edilir.")
    return op(t + " (yalnız ədədi yazın)", ans, code)


def tpl(f, **kw):
    return lambda r: f(r, **kw)


K_BEGIN = mcqs([
    ("CSS nə deməkdir?", "Cascading Style Sheets", ["Computer Style Sheets", "Creative Style System", "Colorful Style Sheets", "Cascading Script Syntax"]),
    ("Mətnin rəngini hansı xassə dəyişir?", "color", ["text-color", "font-color", "background-color", "fill"]),
    ("Elementin fon rəngini hansı xassə dəyişir?", "background-color", ["color", "bgcolor", "fill-color", "back-color"]),
    ("Şriftin ölçüsünü hansı xassə dəyişir?", "font-size", ["text-size", "font-style", "size", "font-weight"]),
    ("Mətni qalın etmək üçün hansı xassə istifadə olunur?", "font-weight: bold", ["font-style: bold", "text-weight: bold", "font: heavy", "text-decoration: bold"]),
    ("Sinif selektoru necə yazılır?", ".ad", ["#ad", "*ad", "ad()", "@ad"]),
    ("id selektoru necə yazılır?", "#ad", [".ad", "*ad", "&ad", "$ad"]),
    ("Mətni mərkəzə düzləndirən xassə hansıdır?", "text-align: center", ["align: center", "text-center: true", "vertical-align: center", "font-align: center"]),
    ("Mətnin altından xətt çəkən xassə hansıdır?", "text-decoration: underline", ["text-style: underline", "font-decoration: underline", "underline: true", "border-bottom-text: 1px"]),
    ("Elementin daxili boşluğu (məzmunla border arası) hansı xassə ilə verilir?", "padding", ["margin", "spacing", "border-spacing", "gap-inside"]),
    ("Elementin xarici boşluğu hansı xassə ilə verilir?", "margin", ["padding", "outline", "border", "spacing"]),
    ("CSS şərhi necə yazılır?", "/* şərh */", ["// şərh", "<!-- şərh -->", "# şərh", "-- şərh"]),
    ("Elementi tamamilə gizlədib yerini də boşaldan xassə hansıdır?", "display: none", ["visibility: hidden", "opacity: 0", "hidden: true", "display: hidden"]),
    ("Bütün elementləri seçən selektor hansıdır?", "*", ["all", "#", "&", "body *all"]),
    ("Siçan üzərinə gələndə stil tətbiq etmək üçün hansı psevdo-sinif istifadə olunur?", ":hover", [":active", ":focus", ":over", ":mouse"]),
    ("Elementin künclərini yuvarlaqlaşdıran xassə hansıdır?", "border-radius", ["corner-radius", "border-round", "radius", "round-corner"]),
])
K_MID = mcqs([
    ("visibility: hidden ilə display: none arasındakı fərq nədir?", "visibility: hidden elementi gizlədir, amma yeri saxlanılır", ["fərq yoxdur", "display: none yeri saxlayır", "visibility: hidden elementi DOM-dan silir", "display: none yalnız mətnə təsir edir"]),
    ("position: absolute olan element nəyə nisbətən yerləşdirilir?", "ən yaxın mövqeli (position: static olmayan) əcdadına", ["həmişə səhifənin kökünə", "valideyninə, mövqeyindən asılı olmayaraq", "pəncərəyə (viewport)", "əvvəlki qonşu elementə"]),
    ("position: fixed olan element nəyə nisbətən yerləşdirilir?", "pəncərəyə (viewport) — səhifə sürüşdürüləndə yerində qalır", ["valideyninə", "body elementinə, sürüşdürmə ilə hərəkət edir", "ən yaxın blok elementə", "əvvəlki elementə"]),
    ("Flexbox-da elementləri əsas ox boyunca düzləndirən xassə hansıdır?", "justify-content", ["align-items", "align-content", "flex-direction", "text-align"]),
    ("Flexbox-da elementləri çarpaz ox boyunca düzləndirən xassə hansıdır?", "align-items", ["justify-content", "flex-wrap", "place-content", "vertical-align"]),
    ("z-index hansı elementlərə təsir edir?", "mövqeli (position static olmayan) və ya flex/grid elementlərinə", ["yalnız img elementlərinə", "bütün elementlərə, position-dan asılı olmayaraq", "yalnız inline elementlərə", "yalnız body elementinə"]),
    ("display: inline-block elementin xüsusiyyəti nədir?", "sətir daxilində durur, amma en və hündürlük qəbul edir", ["yeni sətirdən başlayır və bütün eni tutur", "en və hündürlük qəbul etmir", "gizlədilir", "flex konteyneri olur"]),
    ("::before psevdo-elementinin görünməsi üçün mütləq hansı xassə verilməlidir?", "content", ["display", "position", "visibility", "opacity"]),
    ("CSS dəyişəni necə elan olunur?", "--esas-reng: blue;", ["$esas-reng: blue;", "@esas-reng: blue;", "var esas-reng = blue;", "--esas-reng = blue;"]),
    ("CSS dəyişəninin dəyəri necə istifadə olunur?", "var(--esas-reng)", ["$esas-reng", "--esas-reng()", "@esas-reng", "get(--esas-reng)"]),
    ("Hansı vahid pəncərənin eninin 1%-nə bərabərdir?", "vw", ["vh", "%", "em", "vmax-w"]),
    ("Element > selektoru (məsələn, ul > li) nəyi seçir?", "yalnız birbaşa övladları", ["bütün nəsilləri", "yalnız qonşu elementi", "valideyni", "ilk övladı"]),
    ("A + B selektoru nəyi seçir?", "A-dan dərhal sonra gələn qonşu B elementini", ["A-nın içindəki bütün B-ləri", "A və B-ni birlikdə", "A-dan sonra gələn bütün B qonşularını", "B-nin valideyni olan A-nı"]),
])
K_ADV = mcqs([
    ("Yeni yığılma konteksti (stacking context) yaradan xassə hansıdır?", "opacity: 0.9", ["color: red", "margin: 10px", "display: block", "font-size: 2em"]),
    ("transform animasiyası niyə top/left animasiyasından adətən daha səmərəlidir?", "layout-u yenidən hesablatmır, kompozisiya mərhələsində işləyir", ["daha az kod tələb edir", "yalnız köhnə brauzerlərdə işləyir", "rəngləri dəyişmir", "z-index-i avtomatik artırır"]),
    ("position: sticky olan element necə davranır?", "müəyyən hədd keçilənə qədər normal axında, sonra «yapışmış» kimi qalır", ["həmişə fixed kimi davranır", "həmişə absolute kimi davranır", "gizlənir", "valideyni sürüşdürülə bilməz olur"]),
    ("@supports qaydası nə üçün istifadə olunur?", "brauzerin müəyyən CSS xüsusiyyətini dəstəklədiyini yoxlamaq üçün", ["ekran ölçüsünü yoxlamaq üçün", "şrift yükləmək üçün", "animasiya təyin etmək üçün", "CSS faylını idxal etmək üçün"]),
    ("contain: layout xassəsinin məqsədi nədir?", "elementin daxili düzülüşünün xaricə təsirini təcrid edib performansı artırmaq", ["elementi gizlətmək", "elementin ölçüsünü sabitləmək", "elementə kölgə əlavə etmək", "elementi grid konteyneri etmək"]),
    ("grid-template-areas xassəsi nə edir?", "şəbəkə sahələrinə adlar verib düzülüşü vizual təsvir edir", ["sütun enlərini təyin edir", "sətir boşluqlarını təyin edir", "elementləri gizlədir", "flex istiqamətini dəyişir"]),
    ("Spesifikliyi həmişə sıfır olan psevdo-sinif hansıdır?", ":where()", [":is()", ":not()", ":has()", ":nth-child()"]),
    ("clamp(1rem, 2.5vw, 2rem) nəyi ifadə edir?", "dəyər 2.5vw-dir, amma 1rem-dən kiçik və 2rem-dən böyük ola bilməz", ["üç dəyərin ortalaması", "ən kiçik dəyər həmişə seçilir", "ən böyük dəyər həmişə seçilir", "dəyərlər toplanır"]),
    ("Flex elementində min-width: auto defolt dəyəri hansı problemə səbəb ola bilər?", "uzun məzmun elementi daralmağa qoymur və daşma (overflow) yaradır", ["element heç vaxt görünmür", "flex-grow işləmir", "element sətirdən çıxır", "rəng tətbiq olunmur"]),
    ("Kaskad qatları (@layer) haqqında hansı doğrudur?", "sonra elan olunan qat əvvəlkilərdən üstündür, qatsız stillər isə qatlı stillərdən üstündür", ["qatlar spesifikliyi artırır", "qatlar yalnız animasiyalar üçündür", "ilk elan olunan qat həmişə qalib gəlir", "qatlar !important-ı söndürür"]),
])
O_BEGIN = opens([
    ("Mətnin rəngini dəyişən xassənin adı nədir?", "color"),
    ("Elementin daxili boşluğunu təyin edən xassənin adı nədir?", "padding"),
    ("Elementin xarici boşluğunu təyin edən xassənin adı nədir?", "margin"),
    ("Şriftin ailəsini (məsələn, Arial) təyin edən xassənin adı nədir?", "font-family"),
])
O_MID = opens([
    ("Elementi flex konteynerinə çevirmək üçün display xassəsinə hansı dəyər verilir?", "flex"),
    ("Flex konteynerində elementlərin istiqamətini (sətir/sütun) təyin edən xassə hansıdır?", "flex-direction"),
    ("Elementin şəffaflığını 0–1 arasında təyin edən xassə hansıdır?", "opacity"),
    ("Elementlərin üst-üstə düşmə sırasını təyin edən xassə hansıdır?", "z-index"),
])
O_ADV = opens([
    ("Spesifikliyi həmişə 0 olan funksional psevdo-sinifin adı nədir? (məsələn: :is)", ":where"),
    ("Grid konteynerində sütunların şablonunu təyin edən xassə hansıdır?", "grid-template-columns"),
    ("Brauzerin bir CSS xüsusiyyətini dəstəkləyib-dəstəkləmədiyini yoxlayan at-qayda hansıdır? (@ ilə yazın)", "@supports"),
    ("Animasiyanın açar kadrlarını təyin edən at-qayda hansıdır? (@ ilə yazın)", "@keyframes"),
])

BEGIN_C = [("spec", tpl(c_spec_max, n_max=1)), ("box", c_box), ("ms", c_margin_short), ("hex", c_hex)] + K_BEGIN
BEGIN_O = [("box", tpl(c_box, closed=False)), ("ms", tpl(c_margin_short, closed=False)), ("hex", tpl(c_hex, closed=False))] + O_BEGIN
MID_C = [("spec", tpl(c_spec_max, n_max=2)), ("casc", c_cascade), ("bb", tpl(c_box, border_box=True)), ("em", c_em), ("rem", tpl(c_em, rem=True)),
         ("media", c_media), ("pct", c_percent)] + K_MID
MID_O = [("spec", tpl(c_spec_open, n_max=2)), ("bb", tpl(c_box, border_box=True, closed=False)), ("em", tpl(c_em, closed=False)), ("pct", tpl(c_percent, closed=False))] + O_MID
ADV_C = [("spec", tpl(c_spec_max, n_max=3, adv=True)), ("casc", tpl(c_cascade, important=True)), ("flex", c_flex), ("grid", c_grid), ("calc", c_calc),
         ("coll", c_collapse)] + K_ADV
ADV_O = [("spec", tpl(c_spec_open, n_max=3, adv=True)), ("flex", tpl(c_flex, closed=False)), ("grid", tpl(c_grid, closed=False)), ("calc", tpl(c_calc, closed=False)),
         ("coll", tpl(c_collapse, closed=False)), ("em", tpl(c_em, closed=False))] + O_ADV
LEVELS = {"beginner": (BEGIN_C, BEGIN_O), "intermediate": (MID_C, MID_O), "advanced": (ADV_C, ADV_O)}


# ======================= 2-ci dəst =======================
K2_BEGIN = mcqs([
    ("Mətnin hərflərini böyük yazmaq üçün hansı xassə istifadə olunur?", "text-transform: uppercase", ["font-variant: big", "text-case: upper", "font-transform: uppercase", "letter-case: upper"]),
    ("Kursiv mətn üçün hansı xassə istifadə olunur?", "font-style: italic", ["font-weight: italic", "text-style: italic", "font: slanted", "text-decoration: italic"]),
    ("Elementə çərçivə (border) əlavə edən düzgün yazılış hansıdır?", "border: 1px solid black;", ["border: black 1px line;", "frame: 1px solid black;", "outline-border: 1px;", "border-style: 1px black;"]),
    ("Sətirlər arasındakı məsafəni hansı xassə təyin edir?", "line-height", ["line-spacing", "letter-spacing", "text-height", "row-gap-text"]),
    ("Hərflər arasındakı məsafəni hansı xassə təyin edir?", "letter-spacing", ["word-spacing", "line-height", "char-gap", "font-spacing"]),
    ("Fon şəklini hansı xassə təyin edir?", "background-image", ["background-src", "image", "bg-picture", "background-file"]),
    ("Siçan elementin üzərinə gələndə kursoru əl şəklində göstərmək üçün nə yazılır?", "cursor: pointer;", ["cursor: hand-only;", "mouse: pointer;", "pointer: hand;", "cursor: click;"]),
    ("Elementin enini hansı xassə təyin edir?", "width", ["size", "length", "wide", "breadth"]),
    ("Daxili CSS səhifəyə hansı teqlə yazılır?", "<style>", ["<css>", "<script>", "<link>", "<design>"]),
    ("Siyahı markerlərini aradan qaldırmaq üçün nə yazılır?", "list-style: none;", ["list-marker: off;", "bullets: none;", "marker: hidden;", "list-type: empty;"]),
], tid="k2")
K2_MID = mcqs([
    ("Flex elementlərinin növbəti sətrə keçməsinə icazə verən xassə hansıdır?", "flex-wrap: wrap", ["flex-flow: break", "wrap: true", "flex-break: auto", "display: wrap"]),
    ("Grid konteynerində sətirlər və sütunlar arasındakı boşluğu təyin edən xassə hansıdır?", "gap", ["spacing", "grid-space", "margin-grid", "cell-padding"]),
    ("Element məzmunu sığmayanda sürüşdürmə zolağı əlavə edən xassə hansıdır?", "overflow: auto", ["scroll: yes", "overflow: visible", "display: scroll", "content: auto"]),
    ("Elementi pəncərənin hündürlüyünün tam ölçüsündə etmək üçün nə yazılır?", "height: 100vh;", ["height: 100%vw;", "height: full;", "height: 100vw;", "height: screen;"]),
    ("Transition xassəsi nə edir?", "xassə dəyişəndə keçidi müəyyən müddətə hamar edir", ["elementi fırladır", "elementi gizlədir", "elementi başqa yerə köçürür", "animasiya açar kadrlarını təyin edir"]),
    ("Elementi 45 dərəcə döndərmək üçün nə yazılır?", "transform: rotate(45deg);", ["rotate: 45;", "transform: turn(45);", "transition: rotate(45deg);", "angle: 45deg;"]),
    ("::after psevdo-elementi harada yaradılır?", "elementin məzmununun sonunda (içində)", ["elementdən sonra qonşu kimi", "elementin valideynində", "sənədin sonunda", "elementin əvvəlində"]),
    ("a:visited selektoru nəyi seçir?", "artıq açılmış (ziyarət edilmiş) keçidləri", ["siçan üzərində olan keçidləri", "klik edilən anda keçidləri", "fokusda olan keçidləri", "bütün keçidləri"]),
    ("Elementin kölgəsini hansı xassə təyin edir?", "box-shadow", ["element-shadow", "shadow", "drop-box", "border-shadow"]),
    ("object-fit: cover şəkil üçün nə edir?", "şəkli nisbətini saxlayaraq bloku tam doldurur, artıq hissəsi kəsilir", ["şəkli bloka sığdırıb boş yer saxlayır", "şəkli nisbətsiz uzadır", "şəkli gizlədir", "şəklin ölçüsünü dəyişmir"]),
], tid="k2")
K2_ADV = mcqs([
    ("will-change xassəsinin məqsədi nədir?", "brauzerə elementin hansı xassəsinin dəyişəcəyini əvvəlcədən bildirib optimallaşdırmaya imkan vermək", ["xassəni dəyişməz etmək", "animasiyanı söndürmək", "elementi gizlətmək", "keşləməni söndürmək"]),
    (":has() psevdo-sinfi nə edir?", "müəyyən elementi ehtiva edən valideyni (və ya elementi) seçir", ["yalnız birbaşa övladı seçir", "boş elementləri seçir", "fokusdakı elementi seçir", "ilk elementi seçir"]),
    ("Konteyner sorğusu (@container) media sorğusundan nə ilə fərqlənir?", "pəncərəyə deyil, valideyn konteynerin ölçüsünə görə şərt qoyur", ["yalnız çap üçün işləyir", "yalnız rəngləri dəyişir", "fərq yoxdur", "JavaScript tələb edir"]),
    ("aspect-ratio: 16 / 9 nə edir?", "elementin en və hündürlük nisbətini 16:9 saxlayır", ["şəkli 16 dəfə böyüdür", "elementi 16 sütuna bölür", "elementi 9 piksel kiçildir", "şriftin ölçüsünü dəyişir"]),
    ("subgrid dəyəri nə imkan verir?", "daxili grid-in valideyn grid-in sətir/sütun xətlərini istifadə etməsinə", ["grid-i flex-ə çevirməyə", "grid-i gizlətməyə", "grid sütunlarını avtomatik silməyə", "grid elementlərini animasiya etməyə"]),
    ("prefers-reduced-motion media sorğusu nə üçün istifadə olunur?", "istifadəçi hərəkətin azaldılmasını seçibsə animasiyaları azaltmaq üçün", ["ekran ölçüsünü yoxlamaq üçün", "qaranlıq rejimi yoxlamaq üçün", "çap rejimi üçün", "yavaş internet üçün"]),
    ("prefers-color-scheme: dark nəyi yoxlayır?", "istifadəçinin sistemdə qaranlıq mövzunu seçib-seçmədiyini", ["ekranın parlaqlığını", "brauzerin versiyasını", "gecə saatını", "printerin rəngini"]),
    ("isolation: isolate xassəsi nə edir?", "yeni yığılma konteksti yaradır", ["elementi DOM-dan ayırır", "elementin stillərini sıfırlayır", "elementi iframe-ə çevirir", "elementi gizlədir"]),
], tid="k2")
O2_BEGIN = opens([
    ("Hərflər arasındakı məsafəni təyin edən xassənin adı nədir?", "letter-spacing"),
    ("Sətirlər arasındakı məsafəni təyin edən xassənin adı nədir?", "line-height"),
    ("Siçan kursorunun formasını dəyişən xassənin adı nədir?", "cursor"),
])
O2_MID = opens([
    ("Elementi döndərmək, böyütmək və ya sürüşdürmək üçün istifadə olunan xassənin adı nədir?", "transform"),
    ("Elementin kölgəsini təyin edən xassənin adı nədir?", "box-shadow"),
    ("Flex elementlərinin növbəti sətrə keçməsini idarə edən xassənin adı nədir?", "flex-wrap"),
])
O2_ADV = opens([
    ("Elementin en və hündürlük nisbətini təyin edən xassənin adı nədir?", "aspect-ratio"),
    ("Konteynerin ölçüsünə görə şərt qoyan at-qayda hansıdır? (@ ilə yazın)", "@container"),
    ("Müəyyən övladı olan valideyni seçməyə imkan verən psevdo-sinif hansıdır? (məsələn: :is)", ":has"),
])
LEVELS2 = {"beginner": (BEGIN_C + K2_BEGIN, BEGIN_O + O2_BEGIN), "intermediate": (MID_C + K2_MID, MID_O + O2_MID), "advanced": (ADV_C + K2_ADV, ADV_O + O2_ADV)}
