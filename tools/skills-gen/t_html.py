"""HTML: hesablanan suallar (siyahı elementləri, entity-lər, cədvəl şəbəkəsi, nisbi URL-lər, formun göndərdiyi sahələr)
və bilik sualları. Hesablamalar Python-da standart qaydalarla aparılır (html.unescape, urllib.parse.urljoin, HTML forma qaydaları)."""
import html
from urllib.parse import urljoin

from skcore import Bad, mcqs, opens

L = "html"
ITEMS = ["Alma", "Armud", "Nar", "Heyva", "Gilas", "Ərik", "Üzüm", "Şaftalı", "Limon", "Banan"]


def mcq(t, a, d, code=None, why=""):
    d = [x for x in dict.fromkeys(d) if x != a]
    if len(d) < 4:
        raise Bad
    return dict(kind="mcq", t=t, a=a, d=d[:4], code=code, lang=L, why=why)


def op(t, ans, code=None, why=""):
    return dict(kind="open", t=t, ans=str(ans), code=code, lang=L, why=why)


def near(v, lo=0):
    return [str(x) for x in [v + 1, v - 1, v + 2, v - 2, v + 3] if x >= lo and x != v]


# ---------------- hesablanan şablonlar ----------------
def _list_html(r, depth_max):
    """Görünən li sayını hesablayan siyahı. Şərhə alınmış və hidden atributlu li-lər görünmür."""
    lines, vis = [], 0
    names = iter(r.sample(ITEMS, len(ITEMS)))
    tag = r.choice(["ul", "ol"])
    lines.append(f"<{tag}>")
    n = r.randint(3, 5)
    for i in range(n):
        kind = r.random()
        nm = next(names, "Element")
        if kind < 0.15:
            lines.append(f"  <!-- <li>{nm}</li> -->")
        elif kind < 0.27:
            lines.append(f"  <li hidden>{nm}</li>")
        elif depth_max and kind < 0.5:
            sub = r.randint(2, 3)
            lines.append(f"  <li>{nm}")
            lines.append("    <ul>")
            for j in range(sub):
                lines.append(f"      <li>{nm} {j + 1}</li>")
            lines.append("    </ul>")
            lines.append("  </li>")
            vis += 1 + sub
        else:
            lines.append(f"  <li>{nm}</li>")
            vis += 1
    lines.append(f"</{tag}>")
    return "\n".join(lines), vis


def c_list_count(r, depth=1, closed=True):
    code, vis = _list_html(r, depth)
    t = "Brauzerdə bu kod göstəriləndə neçə siyahı elementi (li) görünəcək?"
    why = "Şərh (<!-- -->) içindəki və hidden atributlu elementlər göstərilmir; daxili siyahının elementləri də sayılır."
    return mcq(t, str(vis), near(vis), code, why) if closed else op(t, vis, code, why)


def c_entities(r, closed=True):
    variants = [("5 &lt; 7 &amp;&amp; 9 &gt; 3", ["5 &lt; 7 &amp;&amp; 9 &gt; 3", "5 < 7 & 9 > 3", "5 lt 7 amp amp 9 gt 3", "5 7 9 3"]),
                ("&copy; 2025 Şirkət", ["&copy; 2025 Şirkət", "(c) 2025 Şirkət", "copy 2025 Şirkət", "2025 Şirkət"]),
                ("&lt;b&gt;qalın&lt;/b&gt;", ["qalın", "&lt;b&gt;qalın&lt;/b&gt;", "<qalın>", "b qalın b"]),
                ("Qiymət: 10&nbsp;AZN", ["Qiymət: 10&nbsp;AZN", "Qiymət: 10nbspAZN", "Qiymət: 10AZN", "Qiymət: 10;AZN"]),
                ("A &amp;lt; B", ["A < B", "A &amp;lt; B", "A & B", "A lt B"])]
    src, wrong = r.choice(variants)
    shown = html.unescape(src).replace("\xa0", " ")
    code = f"<p>{src}</p>"
    t = "Bu abzas brauzerdə hansı mətn kimi görünür?"
    why = "&lt; → <, &gt; → >, &amp; → &, &copy; → ©, &nbsp; → qırılmaz boşluq."
    if not closed:
        raise Bad
    return mcq(t, shown, wrong, code, why)


def _table(r):
    """colspan/rowspan olan cədvəl; sütun sayını və td sayını qaytarır."""
    cols = r.randint(3, 4)
    rows = r.randint(2, 3)
    occupied = [[False] * cols for _ in range(rows)]
    lines, tds = ["<table border=\"1\">"], 0
    for i in range(rows):
        lines.append("  <tr>")
        j = 0
        while j < cols:
            if occupied[i][j]:
                j += 1
                continue
            free = 0
            while j + free < cols and not occupied[i][j + free]:
                free += 1
            cs = r.choice([1, 1, 2]) if free >= 2 else 1
            rs = r.choice([1, 1, 2]) if i + 1 < rows else 1
            for di in range(rs):
                for dj in range(cs):
                    occupied[i + di][j + dj] = True
            attrs = (f' colspan="{cs}"' if cs > 1 else "") + (f' rowspan="{rs}"' if rs > 1 else "")
            lines.append(f"    <td{attrs}>{chr(65 + tds)}</td>")
            tds += 1
            j += cs
        lines.append("  </tr>")
    lines.append("</table>")
    if "span" not in "\n".join(lines):
        raise Bad
    return "\n".join(lines), cols, rows, tds


def c_table(r, closed=True):
    code, cols, rows, tds = _table(r)
    k = r.randint(0, 1)
    if k == 0:
        t = "Bu cədvəl neçə sütundan ibarət olacaq?"
        ans = cols
    else:
        t = f"Cədvəl {rows} sətir, {cols} sütundan ibarətdir. Kodda neçə td elementi var?"
        ans = tds
    why = "colspan xananı üfüqi, rowspan isə şaquli istiqamətdə genişləndirir."
    return mcq(t, str(ans), near(ans, 1), code, why) if closed else op(t, ans, code, why)


BASES = ["https://site.az/kurs/html/dars.html", "https://site.az/a/b/c.html", "https://shop.az/mehsullar/index.html", "https://site.az/blog/2025/yazi.html"]
HREFS = ["sekil.png", "./img/logo.png", "../css/stil.css", "/haqqinda.html", "../../index.html", "?sehife=2", "#bolme", "//cdn.site.az/app.js", "img/../x.png"]


def c_url(r, closed=True):
    base, href = r.choice(BASES), r.choice(HREFS)
    ans = urljoin(base, href)
    code = f"<!-- Səhifənin ünvanı: {base} -->\n<a href=\"{href}\">Keçid</a>"
    t = "Keçidə klikləyəndə brauzer hansı ünvana gedəcək?"
    if not closed:
        raise Bad
    wrong = [urljoin(base, h) for h in HREFS if urljoin(base, h) != ans] + [base.rsplit("/", 1)[0] + "/" + href.lstrip("./"), "https://site.az/" + href.lstrip("./")]
    seen = []
    for w in wrong:
        if w not in seen and w != ans:
            seen.append(w)
    r.shuffle(seen)
    return mcq(t, ans, seen, code, "Nisbi ünvan cari səhifənin qovluğuna görə həll olunur: «../» bir qovluq yuxarı, «/» saytın kökü deməkdir.")


def c_form(r, closed=True):
    fields = []
    cnt = 0
    names = r.sample(["ad", "soyad", "yas", "seher", "email", "tel", "kod", "qeyd"], 6)
    for nm in names:
        kind = r.choice(["text", "text", "hidden", "disabled", "noname", "checkbox_on", "checkbox_off", "readonly"])
        if kind == "text":
            fields.append(f'  <input type="text" name="{nm}" value="1">'); cnt += 1
        elif kind == "hidden":
            fields.append(f'  <input type="hidden" name="{nm}" value="1">'); cnt += 1
        elif kind == "disabled":
            fields.append(f'  <input type="text" name="{nm}" value="1" disabled>')
        elif kind == "noname":
            fields.append(f'  <input type="text" value="{nm}">')
        elif kind == "checkbox_on":
            fields.append(f'  <input type="checkbox" name="{nm}" value="1" checked>'); cnt += 1
        elif kind == "checkbox_off":
            fields.append(f'  <input type="checkbox" name="{nm}" value="1">')
        else:
            fields.append(f'  <input type="text" name="{nm}" value="1" readonly>'); cnt += 1
    code = '<form action="/gonder" method="get">\n' + "\n".join(fields) + '\n  <input type="submit">\n</form>'
    t = "İstifadəçi heç nəyi dəyişmədən formu göndərir. URL-də neçə ad=dəyər cütü olacaq? (submit düyməsinin adı yoxdur)"
    why = "disabled sahələr, name atributu olmayan sahələr və işarələnməmiş checkbox-lar göndərilmir; hidden və readonly sahələr göndərilir."
    return mcq(t, str(cnt), near(cnt), code, why) if closed else op(t, cnt, code, why)


def c_heading_tag(r, closed=True):
    lv = r.randint(1, 6)
    code = f"<h{lv}>Başlıq</h{lv}>"
    t = "Bu başlığın səviyyəsi neçədir (1 — ən vacib)?"
    return mcq(t, str(lv), near(lv, 1), code) if closed else op(t, lv, code)


def c_nesting(r, closed=True):
    """Ən dərin yuvalanma səviyyəsi (body daxilində)."""
    depth = r.randint(3, 5)
    tags = r.sample(["div", "section", "article", "p", "span", "ul", "li", "nav", "main", "header"], depth)
    # p içində blok element olmasın deyə p və span-ı sona yaxın saxlayırıq
    tags = [t for t in tags if t not in ("p", "span", "li", "ul")] + [t for t in tags if t in ("ul", "li")] + [t for t in tags if t in ("p", "span")]
    if "li" in tags and "ul" in tags and tags.index("li") < tags.index("ul"):
        raise Bad
    if ("li" in tags) != ("ul" in tags) or (("li" in tags) and tags.index("li") != tags.index("ul") + 1):
        raise Bad
    lines = []
    for i, tg in enumerate(tags):
        lines.append("  " * i + f"<{tg}>")
    lines.append("  " * depth + "Mətn")
    for i, tg in reversed(list(enumerate(tags))):
        lines.append("  " * i + f"</{tg}>")
    t = f"«Mətn» sözünü birbaşa əhatə edən element hansıdır və onun neçə əcdad elementi var (body-ni saymadan)?"
    ans = f"{tags[-1]}, {depth - 1}"
    wrong = [f"{tags[0]}, {depth - 1}", f"{tags[-1]}, {depth}", f"{tags[-2]}, {depth - 2}", f"{tags[-1]}, {depth - 2}", f"{tags[0]}, {depth}"]
    if not closed:
        raise Bad
    return mcq(t, ans, wrong, "\n".join(lines), "Ən daxili teq mətni birbaşa əhatə edir; ondan yuxarıdakı teqlər onun əcdadlarıdır.")


def c_count_tag(r, closed=True):
    tags = ["p", "a", "img", "li", "span", "br"]
    target = r.choice(["p", "a", "img", "span"])
    parts, cnt = [], 0
    for _ in range(r.randint(5, 8)):
        tg = r.choice(tags)
        if tg == target:
            cnt += 1
        if tg == "img":
            parts.append('<img src="x.png" alt="şəkil">')
        elif tg == "br":
            parts.append("<br>")
        elif tg == "li":
            parts.append("<ul><li>bənd</li></ul>")
        elif tg == "a":
            parts.append('<a href="#">keçid</a>')
        else:
            parts.append(f"<{tg}>mətn</{tg}>")
    if r.random() < 0.5:
        c = f"<!-- <{target}>gizli</{target}> -->" if target != "img" else '<!-- <img src="y.png"> -->'
        parts.insert(r.randrange(len(parts) + 1), c)
    code = "<div>\n  " + "\n  ".join(parts) + "\n</div>"
    t = f"Brauzer bu kodu təhlil edəndə DOM-da neçə <{target}> elementi yaranacaq?"
    why = "Şərhin içindəki teqlər element yaratmır."
    return mcq(t, str(cnt), near(cnt), code, why) if closed else op(t, cnt, code, why)


def c_bold(r, closed=True):
    words = r.sample(["kitab", "dəniz", "günəş", "qələm", "bulud", "çiçək", "yol", "dağ", "ulduz", "meşə"], 4)
    bold_tag = r.choice(["strong", "b"])
    others = r.sample(["em", "i", "u", "small", "mark", "code"], 3)
    tags = [bold_tag] + others
    r.shuffle(tags)
    code = "<p>" + " ".join(f"<{tg}>{w}</{tg}>" for tg, w in zip(tags, words)) + "</p>"
    ans = words[tags.index(bold_tag)]
    if not closed:
        raise Bad
    return mcq("Brauzerin defolt stilləri ilə hansı söz qalın (bold) görünür?", ans, [w for w in words if w != ans] + ["heç biri"], code,
               "<strong> və <b> defolt olaraq qalın; <em> və <i> kursiv, <u> altıxətli, <mark> fonla vurğulanmış göstərilir.")


def _roman(n):
    vals = [(10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")]
    s = ""
    for v, c in vals:
        while n >= v:
            s += c
            n -= v
    return s


def c_ol(r, mode=0, closed=True):
    n = r.randint(3, 5)
    st = r.randint(2, 6)
    items = r.sample(ITEMS, n)
    k = r.randrange(n)
    if mode == 0:
        attrs, num = f' start="{st}"', st + k
        lab = str(num)
        wrong = [str(st + k + 1), str(st + k - 1), str(k + 1), str(st), str(k)]
    elif mode == 1:
        tp = r.choice(["A", "a", "i"])
        attrs = f' type="{tp}" start="{st}"'
        num = st + k
        lab = {"A": chr(64 + num), "a": chr(96 + num), "i": _roman(num)}[tp]
        alt = lambda m: {"A": chr(64 + m), "a": chr(96 + m), "i": _roman(m)}[tp]
        wrong = [alt(num + 1), alt(num - 1) if num > 1 else alt(num + 2), alt(k + 1) if k + 1 != num else alt(num + 3), str(num), alt(st)]
    else:
        attrs = f' reversed start="{st + n}"'
        num = st + n - k
        lab = str(num)
        wrong = [str(st + n + k), str(num + 1), str(num - 1), str(k + 1), str(st + k)]
    code = f"<ol{attrs}>\n" + "\n".join(f"  <li>{x}</li>" for x in items) + "\n</ol>"
    t = f"Siyahıda «{items[k]}» elementinin qarşısında hansı nömrə (marker) göstəriləcək?"
    why = "start ilk nömrəni, type nömrələmə növünü (A, a, i), reversed isə azalan sıranı təyin edir."
    return mcq(t, lab, wrong, code, why) if closed else op(t, lab, code, why)


def tpl(f, **kw):
    return lambda r: f(r, **kw)


# ---------------- bilik sualları ----------------
K_BEGIN = mcqs([
    ("HTML nə deməkdir?", "HyperText Markup Language", ["HighText Machine Language", "Hyperlink and Text Markup Language", "Home Tool Markup Language", "Hyper Transfer Markup Language"]),
    ("Ən vacib (ən böyük) başlıq hansı teqlə yazılır?", "<h1>", ["<h6>", "<head>", "<header>", "<title>"]),
    ("Keçid (link) yaratmaq üçün hansı teq istifadə olunur?", "<a>", ["<link>", "<href>", "<url>", "<nav>"]),
    ("Keçidin ünvanı hansı atributda yazılır?", "href", ["src", "link", "url", "target"]),
    ("Şəkil əlavə etmək üçün hansı teq istifadə olunur?", "<img>", ["<image>", "<picture-src>", "<pic>", "<src>"]),
    ("Şəkil yüklənmədikdə göstərilən alternativ mətn hansı atributla verilir?", "alt", ["title", "src", "text", "caption"]),
    ("Nömrəli (sıralı) siyahı hansı teqlə yaradılır?", "<ol>", ["<ul>", "<li>", "<dl>", "<list>"]),
    ("Sətir keçidi (yeni sətir) üçün hansı teq istifadə olunur?", "<br>", ["<lb>", "<break>", "<newline>", "<hr>"]),
    ("Səhifənin brauzer tabında görünən adı hansı teqlə verilir?", "<title>", ["<head>", "<meta>", "<h1>", "<name>"]),
    ("Cədvəldə sətir hansı teqlə yaradılır?", "<tr>", ["<td>", "<th>", "<row>", "<table-row>"]),
    ("Cədvəldə başlıq xanası hansı teqlə yazılır?", "<th>", ["<td>", "<thead>", "<head>", "<caption>"]),
    ("Keçidi yeni tabda açmaq üçün hansı atribut istifadə olunur?", "target=\"_blank\"", ["new=\"tab\"", "open=\"new\"", "href=\"_blank\"", "rel=\"new\""]),
    ("HTML şərhi necə yazılır?", "<!-- şərh -->", ["// şərh", "/* şərh */", "# şərh", "<comment>şərh</comment>"]),
    ("Hansı teq mətni qalın göstərir və semantik olaraq vacibliyi bildirir?", "<strong>", ["<b-important>", "<bold>", "<em>", "<i>"]),
    ("Hansı teq boş (bağlanış teqi olmayan) elementdir?", "<img>", ["<p>", "<div>", "<span>", "<a>"]),
    ("HTML5 sənədinin ilk sətri hansıdır?", "<!DOCTYPE html>", ["<html5>", "<!HTML>", "<?xml html?>", "<doctype=html5>"]),
    ("Səhifənin görünən məzmunu hansı teqin içində yerləşir?", "<body>", ["<head>", "<html-content>", "<main-body>", "<meta>"]),
    ("Üfüqi ayırıcı xətt hansı teqlə çəkilir?", "<hr>", ["<line>", "<br>", "<hl>", "<sep>"]),
])
K_MID = mcqs([
    ("Səhifənin əsas, unikal məzmunu üçün hansı semantik teq istifadə olunur?", "<main>", ["<section>", "<body>", "<content>", "<article-main>"]),
    ("Naviqasiya keçidləri qrupu üçün hansı semantik teq uyğundur?", "<nav>", ["<menu-links>", "<links>", "<aside>", "<header-nav>"]),
    ("Müstəqil şəkildə paylaşıla bilən məzmun (məsələn, bloq yazısı) üçün hansı teq uyğundur?", "<article>", ["<section>", "<div>", "<aside>", "<blog>"]),
    ("Formdakı sahənin doldurulmasını məcburi edən atribut hansıdır?", "required", ["mandatory", "validate", "must", "needed"]),
    ("<label for=\"email\"> hansı elementlə əlaqələnir?", "id=\"email\" olan elementlə", ["name=\"email\" olan elementlə", "class=\"email\" olan elementlə", "type=\"email\" olan elementlə", "ilk input elementi ilə"]),
    ("E-poçt ünvanı üçün yoxlama aparan input tipi hansıdır?", "type=\"email\"", ["type=\"mail\"", "type=\"text-email\"", "type=\"address\"", "type=\"e-mail\""]),
    ("Radio düymələrinin bir qrupa birləşməsi üçün nə eyni olmalıdır?", "name atributu", ["id atributu", "value atributu", "class atributu", "type və value birlikdə"]),
    ("Formun məlumatı URL-də göstərmədən göndərməsi üçün hansı metod istifadə olunur?", "POST", ["GET", "PUT-URL", "SEND", "HIDE"]),
    ("Mobil cihazlarda düzgün miqyas üçün hansı meta teq istifadə olunur?", "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">", ["<meta charset=\"mobile\">", "<meta name=\"mobile\" content=\"yes\">", "<meta http-equiv=\"viewport\">", "<meta name=\"scale\" content=\"1\">"]),
    ("Sənədin simvol kodlaşdırmasını UTF-8 təyin edən teq hansıdır?", "<meta charset=\"UTF-8\">", ["<meta encoding=\"UTF-8\">", "<charset>UTF-8</charset>", "<meta lang=\"UTF-8\">", "<html charset=\"utf\">"]),
    ("Video əlavə etmək üçün hansı HTML5 teqi istifadə olunur?", "<video>", ["<media>", "<movie>", "<embed-video>", "<mp4>"]),
    ("<div> ilə <span> arasındakı əsas fərq nədir?", "div blok, span isə sətirdaxili (inline) elementdir", ["fərq yoxdur", "span blok, div sətirdaxilidir", "div yalnız mətn saxlayır", "span yalnız şəkil saxlayır"]),
    ("data-* atributları nə üçündür?", "elementə xüsusi məlumat saxlamaq üçün", ["CSS stillərini qoşmaq üçün", "forma məlumatını göndərmək üçün", "şəkil yükləmək üçün", "SEO üçün açar sözlər yazmaq üçün"]),
    ("Seçim siyahısında (select) variant hansı teqlə yazılır?", "<option>", ["<item>", "<choice>", "<li>", "<select-item>"]),
])
K_ADV = mcqs([
    ("Skriptin HTML təhlilini bloklamadan yüklənib, təhlil bitdikdən sonra sıra ilə icra olunması üçün hansı atribut istifadə olunur?", "defer", ["async", "lazy", "preload", "nomodule"]),
    ("async atributlu skriptlər haqqında hansı doğrudur?", "yükləndiyi kimi icra olunur, icra sırası təmin edilmir", ["həmişə sənəddəki sıra ilə icra olunur", "yalnız səhifə tam yüklənəndən sonra icra olunur", "heç vaxt bloklamır və icra olunmur", "yalnız modullar üçündür"]),
    ("Şəklin yalnız ekrana yaxınlaşanda yüklənməsi üçün hansı atribut istifadə olunur?", "loading=\"lazy\"", ["defer", "async", "lazy=\"true\"", "preload=\"none\""]),
    ("ARIA atributlarının əsas məqsədi nədir?", "yardımçı texnologiyalar (ekran oxuyucuları) üçün əlçatanlığı artırmaq", ["səhifənin sürətini artırmaq", "SEO reytinqini yüksəltmək", "animasiya yaratmaq", "formları yoxlamaq"]),
    ("Fərqli ekran ölçüləri üçün fərqli şəkil faylları təklif etmək üçün <img>-də hansı atribut istifadə olunur?", "srcset", ["srcs", "media", "sizes-src", "altset"]),
    ("<template> elementinin məzmunu haqqında hansı doğrudur?", "səhifədə göstərilmir, JavaScript ilə klonlanaraq istifadə olunur", ["dərhal göstərilir", "yalnız CSS-də istifadə olunur", "serverə göndərilir", "iframe kimi yüklənir"]),
    ("Keçiddə rel=\"noopener\" nə üçün istifadə olunur?", "yeni açılan səhifənin window.opener vasitəsilə əvvəlki səhifəyə çıxışını kəsmək üçün", ["keçidi axtarış sistemlərindən gizlətmək üçün", "keçidi əvvəlcədən yükləmək üçün", "keçidi eyni tabda açmaq üçün", "keçidin rəngini dəyişmək üçün"]),
    ("Sənədin ilkin (canonical) ünvanını axtarış sistemlərinə bildirmək üçün nə istifadə olunur?", "<link rel=\"canonical\" href=\"...\">", ["<meta name=\"canonical\">", "<a rel=\"main\">", "<base href=\"...\">", "<link rel=\"index\">"]),
    ("Bir səhifədə neçə <main> elementi görünə bilər (hidden olmayan)?", "yalnız bir", ["istənilən sayda", "ən çox iki", "heç biri — köhnəlib", "hər section üçün bir"]),
    ("<base href=\"https://site.az/a/\"> teqi nəyə təsir edir?", "səhifədəki bütün nisbi ünvanların həll olunmasına", ["yalnız şəkillərə", "yalnız CSS fayllarına", "səhifənin dilinə", "formların metoduna"]),
    ("<input type=\"number\" min=\"1\" max=\"10\" step=\"3\"> üçün hansı dəyər etibarlıdır (valid)?", "7", ["5", "6", "11", "0"]),
    ("Daxili çərçivədə (iframe) başqa saytı yükləyəndə onun imkanlarını məhdudlaşdırmaq üçün hansı atribut istifadə olunur?", "sandbox", ["secure", "restrict", "frameborder", "csp"]),
    ("<button> elementinin forma daxilində defolt tipi nədir?", "submit", ["button", "reset", "none", "click"]),
    ("<picture> elementi nə üçündür?", "şərtlərə (media, format) görə fərqli şəkil mənbələri təklif etmək üçün", ["şəkil qalereyası yaratmaq üçün", "şəkli çəkmək (canvas) üçün", "şəkillərə başlıq əlavə etmək üçün", "SVG faylı yaratmaq üçün"]),
])

K_BEGIN2 = mcqs([
    ("Mətni kursivlə göstərib vurğu bildirən teq hansıdır?", "<em>", ["<strong>", "<i-em>", "<italic>", "<emph>"]),
    ("Elementə unikal identifikator vermək üçün hansı atribut istifadə olunur?", "id", ["class", "name", "key", "uid"]),
    ("Bir neçə elementə eyni CSS stilini tətbiq etmək üçün adətən hansı atribut istifadə olunur?", "class", ["id", "style-group", "name", "type"]),
    ("<a href=\"mailto:info@site.az\"> keçidi nə edir?", "e-poçt proqramında yeni məktub açır", ["səhifəni yeniləyir", "faylı yükləyir", "telefon zəngi edir", "keçid işləmir"]),
    ("Şəklin enini piksel ilə təyin edən atribut hansıdır?", "width", ["size", "w", "length", "scale"]),
    ("Cədvəlin başlığını (adını) göstərən teq hansıdır?", "<caption>", ["<title>", "<th>", "<thead-title>", "<label>"]),
    ("Elementə birbaşa CSS yazmaq üçün hansı atribut istifadə olunur?", "style", ["css", "class", "design", "font"]),
    ("Elementin üzərinə siçan gətiriləndə ipucu mətni göstərən atribut hansıdır?", "title", ["alt", "tooltip", "hint", "info"]),
    ("Hansı element blok (block) elementdir?", "<p>", ["<span>", "<a>", "<strong>", "<img>"]),
    ("Hansı element sətirdaxili (inline) elementdir?", "<span>", ["<div>", "<p>", "<h2>", "<ul>"]),
    ("Səhifəyə xarici CSS faylı hansı teqlə qoşulur?", "<link rel=\"stylesheet\" href=\"stil.css\">", ["<style src=\"stil.css\">", "<css href=\"stil.css\">", "<script src=\"stil.css\">", "<link src=\"stil.css\">"]),
    ("Səhifənin dilini (məsələn, Azərbaycan dili) göstərmək üçün <html> teqinə hansı atribut yazılır?", "lang=\"az\"", ["language=\"az\"", "dir=\"az\"", "locale=\"az\"", "charset=\"az\""]),
    ("Tərif siyahısı (termin və izah) üçün hansı teq istifadə olunur?", "<dl>", ["<ol>", "<ul>", "<def>", "<tl>"]),
    ("Kiçik mətni (məsələn, qeyd) defolt olaraq kiçik şriftlə göstərən teq hansıdır?", "<small>", ["<mini>", "<little>", "<sub-text>", "<tiny>"]),
], tid="mcq2")
O_BEGIN = opens([
    ("Paraqraf (abzas) yaratmaq üçün hansı teq istifadə olunur? (yalnız teqin adını yazın, məsələn: div)", "p"),
    ("Şəklin fayl ünvanı hansı atributda yazılır? (yalnız atributun adını yazın)", "src"),
    ("Nömrəsiz (markerli) siyahı yaradan teqin adı nədir?", "ul"),
    ("Siyahı elementini yaradan teqin adı nədir?", "li"),
    ("Cədvəl xanası (adi məlumat xanası) hansı teqlə yazılır? (yalnız adı)", "td"),
    ("Mətni kursivlə göstərib vurğu bildirən semantik teqin adı nədir? (2 hərf)", "em"),
    ("Səhifənin meta məlumatları, title və stil qoşulmaları hansı teqin içində yerləşir?", "head"),
    ("<a> teqində keçidin ünvanını göstərən atributun adı nədir?", "href"),
])
O_MID = opens([
    ("Form sahəsinin yanında görünən izah mətnini sahə ilə əlaqələndirən teqin adı nədir?", "label"),
    ("Çoxsətirli mətn sahəsi yaradan teqin adı nədir?", "textarea"),
    ("Açılan seçim siyahısı (dropdown) yaradan teqin adı nədir?", "select"),
    ("Formun məlumatı göndərəcəyi ünvan hansı atributda yazılır?", "action"),
    ("Sahədə istifadəçi heç nə yazmayanda görünən boz ipucu mətni hansı atributla verilir?", "placeholder"),
    ("Cədvəldə xananı iki sütun genişliyinə yaymaq üçün hansı atribut istifadə olunur?", "colspan"),
    ("Səhifənin yuxarı hissəsi (loqo, menyu) üçün semantik teqin adı nədir?", "header"),
    ("Səhifənin alt hissəsi (müəllif hüquqları, əlaqə) üçün semantik teqin adı nədir?", "footer"),
])
O_ADV = opens([
    ("Skriptin HTML təhlilini bloklamadan yüklənib, təhlil bitdikdən sonra icra olunması üçün hansı atribut yazılır?", "defer"),
    ("Şəklin fərqli ölçüdə versiyalarını vergüllə sadalamaq üçün istifadə olunan <img> atributunun adı nədir?", "srcset"),
    ("Ekran oxuyucusuna elementin adını bildirmək üçün istifadə olunan ARIA atributu nədir? (aria-... formasında)", "aria-label"),
    ("Səhifədəki bütün nisbi ünvanlar üçün əsas URL təyin edən teqin adı nədir?", "base"),
    ("JavaScript-lə klonlanmaq üçün göstərilməyən HTML fraqmenti saxlayan teqin adı nədir?", "template"),
    ("<details> elementinin həmişə görünən başlığını təyin edən teqin adı nədir?", "summary"),
    ("<input> elementində dəyəri müntəzəm ifadə ilə yoxlamaq üçün hansı atribut istifadə olunur?", "pattern"),
    ("<iframe>-in imkanlarını məhdudlaşdıran atributun adı nədir?", "sandbox"),
])

BEGIN_C = [("list", tpl(c_list_count, depth=0)), ("ent", c_entities), ("head", c_heading_tag), ("cnt", c_count_tag), ("bold", c_bold), ("ol", c_ol)] + K_BEGIN + K_BEGIN2
BEGIN_O = [("list", tpl(c_list_count, depth=0, closed=False)), ("cnt", tpl(c_count_tag, closed=False)), ("ol", tpl(c_ol, closed=False))] + O_BEGIN
MID_C = [("list", tpl(c_list_count, depth=1)), ("table", c_table), ("form", c_form), ("nest", c_nesting), ("ol", tpl(c_ol, mode=1))] + K_MID
MID_O = [("list", tpl(c_list_count, depth=1, closed=False)), ("table", tpl(c_table, closed=False)), ("ol", tpl(c_ol, mode=1, closed=False))] + O_MID
ADV_C = [("url", c_url), ("form", c_form), ("table", c_table), ("ol", tpl(c_ol, mode=2))] + K_ADV
ADV_O = [("form", tpl(c_form, closed=False)), ("table", tpl(c_table, closed=False)), ("ol", tpl(c_ol, mode=2, closed=False))] + O_ADV
LEVELS = {"beginner": (BEGIN_C, BEGIN_O), "intermediate": (MID_C, MID_O), "advanced": (ADV_C, ADV_O)}


# ======================= 2-ci dəst =======================
K2_BEGIN = mcqs([
    ("Mətni altından xətt çəkilmiş göstərən teq hansıdır?", "<u>", ["<ul>", "<under>", "<line>", "<s>"]),
    ("Üstündən xətt çəkilmiş (artıq keçərli olmayan) mətn üçün hansı teq istifadə olunur?", "<s>", ["<u>", "<strike-line>", "<del-text>", "<cross>"]),
    ("Kimyəvi formulda aşağı indeks (H₂O) üçün hansı teq istifadə olunur?", "<sub>", ["<sup>", "<low>", "<small>", "<index>"]),
    ("Riyazi qüvvət (x²) üçün yuxarı indeks hansı teqlə yazılır?", "<sup>", ["<sub>", "<top>", "<pow>", "<up>"]),
    ("Səhifəyə favicon (tab ikonu) hansı teqlə qoşulur?", "<link rel=\"icon\" href=\"favicon.ico\">", ["<img rel=\"icon\">", "<meta icon=\"favicon.ico\">", "<icon src=\"favicon.ico\">", "<favicon href=\"favicon.ico\">"]),
    ("Cədvəlin başlıq sətirlərini qruplaşdıran teq hansıdır?", "<thead>", ["<th>", "<header>", "<caption>", "<tophead>"]),
    ("Keçidə klikləyəndə telefon nömrəsinə zəng etmək üçün href necə yazılır?", "tel:+994501234567", ["call:+994501234567", "phone:+994501234567", "mailto:+994501234567", "sms-call:+994501234567"]),
    ("Elementi səhifədə gizlədən HTML atributu hansıdır?", "hidden", ["invisible", "display", "secret", "none"]),
    ("Daxili səhifə bölməsinə (id=\"elaqe\") keçid necə yazılır?", "<a href=\"#elaqe\">", ["<a href=\"elaqe\">", "<a href=\".elaqe\">", "<a link=\"#elaqe\">", "<a id=\"#elaqe\">"]),
    ("Sitat bloku (uzun sitat) üçün hansı teq istifadə olunur?", "<blockquote>", ["<quote-block>", "<q-long>", "<cite-block>", "<pre>"]),
], tid="k2")
K2_MID = mcqs([
    ("Formdakı sahələri məntiqi qrupa ayırıb çərçivəyə alan teq hansıdır?", "<fieldset>", ["<group>", "<formgroup>", "<section>", "<frame>"]),
    ("<fieldset> qrupunun başlığı hansı teqlə yazılır?", "<legend>", ["<caption>", "<label>", "<title>", "<summary>"]),
    ("Sahədə yalnız 1-dən 10-a qədər ədəd seçmək üçün sürüşdürmə zolağı hansı input tipi ilə yaradılır?", "type=\"range\"", ["type=\"slider\"", "type=\"number-range\"", "type=\"scroll\"", "type=\"level\""]),
    ("Tarix seçmək üçün hansı input tipi istifadə olunur?", "type=\"date\"", ["type=\"calendar\"", "type=\"day\"", "type=\"datetime-picker\"", "type=\"time-date\""]),
    ("Rəng seçmək üçün hansı input tipi istifadə olunur?", "type=\"color\"", ["type=\"rgb\"", "type=\"palette\"", "type=\"hex\"", "type=\"colour-picker\""]),
    ("<datalist> elementi nə üçündür?", "input sahəsinə təklif olunan variantlar siyahısı vermək üçün", ["cədvəl yaratmaq üçün", "verilənləri serverə göndərmək üçün", "tərif siyahısı üçün", "seçim düymələri üçün"]),
    ("Şəkil və onun başlığını semantik olaraq birləşdirən teq hansıdır?", "<figure> və <figcaption>", ["<img> və <caption>", "<picture> və <title>", "<div> və <label>", "<frame> və <legend>"]),
    ("Əsas məzmundan ayrı, əlavə məlumat (yan panel) üçün semantik teq hansıdır?", "<aside>", ["<side>", "<nav>", "<section>", "<sidebar>"]),
    ("<audio controls> atributu nə edir?", "brauzerin oynatma idarəetmə düymələrini göstərir", ["səsi avtomatik başladır", "səsi təkrarlayır", "səsi söndürür", "səsi yükləmir"]),
    ("Formun fayl yükləyə bilməsi üçün hansı enctype lazımdır?", "multipart/form-data", ["application/json", "text/plain", "application/x-www-form-urlencoded", "file/upload"]),
], tid="k2")
K2_ADV = mcqs([
    ("<link rel=\"preload\"> nə üçün istifadə olunur?", "vacib resursu (şrift, stil) erkən yükləmək üçün", ["resursu gecikdirmək üçün", "səhifəni keşdən silmək üçün", "keçidi gizlətmək üçün", "yeni tab açmaq üçün"]),
    ("Open Graph meta teqləri (og:title və s.) nə üçündür?", "səhifə sosial şəbəkələrdə paylaşılanda başlıq, şəkil və təsviri müəyyən etmək üçün", ["axtarış sistemində reytinqi artırmaq üçün", "səhifəni şifrələmək üçün", "brauzer keşini idarə etmək üçün", "mobil görünüşü təyin etmək üçün"]),
    ("Content Security Policy (CSP) nəyə qarşı qoruyur?", "əsasən XSS hücumlarına — icazəsiz skript və resursların yüklənməsinə", ["SQL injection-a", "DDoS hücumlarına", "parolun təxmin edilməsinə", "şəbəkə kəsilməsinə"]),
    ("Shadow DOM nəyi təmin edir?", "veb komponentin daxili DOM və stillərinin səhifədən təcrid olunmasını", ["səhifənin gizli surətini", "elementlərin animasiyasını", "serverdə render olunmanı", "brauzer keşini"]),
    ("<dialog> elementi nə üçündür?", "modal və ya qeyri-modal dialoq pəncərəsi yaratmaq üçün", ["söhbət mesajlarını saxlamaq üçün", "form göndərmək üçün", "cədvəl başlığı üçün", "audio oynatmaq üçün"]),
    ("Əlçatanlıq üçün düymə əvəzinə <div onclick> istifadəsinin əsas problemi nədir?", "klaviatura ilə fokus və aktivləşdirmə, ekran oxuyucusu üçün rol avtomatik olmur", ["div klik hadisəsini dəstəkləmir", "div stil qəbul etmir", "div formu göndərir", "heç bir problem yoxdur"]),
    ("lang atributunun əlçatanlıq üçün əhəmiyyəti nədir?", "ekran oxuyucularının mətni düzgün tələffüz etməsinə kömək edir", ["şrifti dəyişir", "səhifəni tərcümə edir", "mətni sağdan sola yazır", "SEO-nu söndürür"]),
    ("<meta name=\"robots\" content=\"noindex\"> nə edir?", "axtarış sistemlərinə səhifəni indeksləməməyi bildirir", ["səhifəni gizlədir", "botların daxil olmasını tam bloklayır", "səhifəni yükləməyi qadağan edir", "keçidləri söndürür"]),
], tid="k2")
O2_BEGIN = opens([
    ("Aşağı indeks (məsələn, H₂O-dakı 2) üçün hansı teq istifadə olunur? (yalnız adı)", "sub"),
    ("Yuxarı indeks (məsələn, x²) üçün hansı teq istifadə olunur? (yalnız adı)", "sup"),
    ("Cədvəl yaratmaq üçün əsas teqin adı nədir?", "table"),
    ("Üfüqi ayırıcı xətt çəkən teqin adı nədir?", "hr"),
])
O2_MID = opens([
    ("Formdakı sahələri qrupa ayıran teqin adı nədir?", "fieldset"),
    ("<fieldset> qrupunun başlığını yazan teqin adı nədir?", "legend"),
    ("Şəklin semantik başlığını (izahını) yazan teqin adı nədir? (figure daxilində)", "figcaption"),
    ("Yan panel (əlavə məzmun) üçün semantik teqin adı nədir?", "aside"),
])
O2_ADV = opens([
    ("Modal pəncərə yaratmaq üçün nəzərdə tutulmuş HTML elementinin adı nədir?", "dialog"),
    ("İnput sahəsinə təklif siyahısı vermək üçün istifadə olunan elementin adı nədir?", "datalist"),
    ("Fayl yükləyən formun enctype dəyəri nədir?", "multipart/form-data"),
])
LEVELS2 = {"beginner": (BEGIN_C + K2_BEGIN, BEGIN_O + O2_BEGIN), "intermediate": (MID_C + K2_MID, MID_O + O2_MID), "advanced": (ADV_C + K2_ADV, ADV_O + O2_ADV)}
