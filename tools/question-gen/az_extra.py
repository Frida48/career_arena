"""Əlavə quiz (q_extra.py) üçün Azərbaycan dili materialı.

Əsas korpusdan alınan bütün kombinasiyalar əvvəlki quizlərdə işləndiyi üçün bəzi mövzulara yeni, əl ilə işarələnmiş
material əlavə olunur:
- Frazeoloji birləşmələr: hər sinif üçün yeni cümlələr və yeni məna qrupları;
- Mürəkkəb cümlələr (11-ci sinif): yeni cümlələr — həm «Mürəkkəb cümlələr», həm də «Durğu işarələri» mövzusunda işlənir.
Əsas generator (q_az.py) dəyişmir: material yalnız install() çağırılanda əlavə olunur.

Mənaca yaxın frazeologizm qrupları (CONF) eyni sualda bir-birinə distraktor olmur: məsələn, «ürəyi yanmaq» (acımaq)
sualında «kefi pozulmaq» mənası səhv variant kimi göstərilmir, çünki bu, mübahisəli ola bilər.
"""
import az_lex
import az_synt
from az_lex import GROUPS, IS, near_miss, dlevel
from az_synt import TS, TB, SD

NEW_GROUPS = {
    "anlaş": "ortaq dil tapmaq, anlaşmaq", "imtina": "bir işdən imtina etmək", "istə": "nəyəsə həvəslə can atmaq",
    "rəhm": "kiməsə acımaq", "tamah": "tamah salmaq", "ziyarət": "ziyarət etmək, yoluxmaq",
    "hörmət": "hörmətini itirmək", "ağla": "ağlamaq", "tələs": "tələsik hərəkətə gəlmək, çaşqınlıqla tələsmək",
    "razı": "yalvarıb razı salmaq", "inanma": "inanmamaq, etibar etməmək", "xəbər": "xəbər tutmaq (xəbər kiməsə gəlib çatmaq)",
    "izah": "izah etmək, anlatmaq", "sevgi": "kiminsə rəğbətini qazanmaq",
}

# Mənaca yaxın və ya mübahisəli ola biləcək qruplar — bir sualda bir-birinə qarşı işlənmir
_PAIRS = [("rəhm", "kef"), ("rəhm", "kömək"), ("istə", "zəhmət"), ("tələs", "qorx"), ("izah", "anla"), ("anlaş", "birləş"),
          ("hörmət", "utan"), ("xəbər", "dinlə"), ("xəbər", "eşitmə"), ("inanma", "aldat"), ("razı", "aldat"), ("tamah", "gözlə"),
          ("ağla", "kef"), ("ziyarət", "kömək"), ("sevgi", "ruh"), ("sevgi", "anlaş"), ("imtina", "ümid"), ("imtina", "tənbəl"),
          ("razı", "vəd"), ("anlaş", "anla"), ("istə", "gözlə")]
CONF = {}
for a, b in _PAIRS:
    CONF.setdefault(a, set()).add(b)
    CONF.setdefault(b, set()).add(a)

NEW_ID = {  # cümlə: (frazeologizmlər [(birləşmə, qrup)], frazeologizmə oxşar həqiqi mənalı birləşmə varmı)
    9: [
        ("Yeni sinif yoldaşları ilə tez dil tapdı.", [("dil tapmaq", "anlaş")], False),
        ("Babam siqaretdən çoxdan əl çəkib.", [("əl çəkmək", "imtina")], False),
        ("Kiçik qardaşım futbol oynamağa can atırdı.", [("can atmaq", "istə")], False),
        ("Küçədə üşüyən pişiyi görəndə qızın ürəyi yandı.", [("ürəyi yanmaq", "rəhm")], False),
        ("Tülkü kəndlinin toyuqlarına göz dikmişdi.", [("göz dikmək", "tamah")], False),
        ("Bazar günü xəstə dostuma baş çəkdim.", [("baş çəkmək", "ziyarət")], False),
        ("Yalan danışan oğlan hamının gözündən düşdü.", [("gözündən düşmək", "hörmət")], False),
        ("Kitabın sonunu oxuyanda qız göz yaşı tökdü.", [("göz yaşı tökmək", "ağla")], False),
        ("Qonaqların gəldiyini görən ev sahibləri əl-ayağa düşdülər.", [("əl-ayağa düşmək", "tələs")], False),
        ("Uşaq anasını dilə tutdu ki, onu parka aparsın.", [("dilə tutmaq", "razı")], False),
        ("Satıcının sözlərinə gözüm su içmir.", [("gözü su içməmək", "inanma")], False),
        ("Yarışın nəticəsi tezliklə bütün kəndin qulağına çatdı.", [("qulağına çatmaq", "xəbər")], False),
        ("Müəllim çətin məsələni bizə səbirlə başa saldı.", [("başa salmaq", "izah")], False),
        ("Uşaq əlini isti sobadan tez çəkdi.", [], True),
        ("Bağban budaqları kəsib bir yerə yığdı.", [], False),
    ],
    10: [
        ("İşdən çıxarılmaqdan qorxan katib müdirlə dil tapmağa can atırdı.", [("dil tapmaq", "anlaş"), ("can atmaq", "istə")], False),
        ("Həkimin məsləhətindən sonra atam şirniyyatdan əl çəkdi.", [("əl çəkmək", "imtina")], False),
        ("Kimsəsiz uşaqların halına hamının ürəyi yanırdı.", [("ürəyi yanmaq", "rəhm")], False),
        ("Qonşu ölkənin torpaqlarına göz dikən hökmdar müharibəyə başladı.", [("göz dikmək", "tamah")], False),
        ("Bayramda nəvələr nənələrinə baş çəkməyi unutmadılar.", [("baş çəkmək", "ziyarət")], False),
        ("Sözünə əməl etməyən tacir müştərilərin gözündən düşdü.", [("gözündən düşmək", "hörmət")], False),
        ("Oğlunu uzun ayrılıqdan sonra görən ana sevincdən göz yaşı tökdü.", [("göz yaşı tökmək", "ağla")], False),
        ("Müfəttişin gələcəyini eşidən işçilər əl-ayağa düşdülər.", [("əl-ayağa düşmək", "tələs")], False),
        ("Oğlan bacısını dilə tutub onun velosipedini bir günlüyə aldı.", [("dilə tutmaq", "razı")], False),
        ("Bu xəbərin doğruluğuna heç kimin gözü su içmirdi.", [("gözü su içməmək", "inanma")], False),
        ("Yığıncaqda baş verənlər tezliklə rəhbərin qulağına çatdı.", [("qulağına çatmaq", "xəbər")], False),
        ("Təcrübəli mühəndis cihazın iş prinsipini gənclərə ətraflı başa saldı.", [("başa salmaq", "izah")], False),
        ("Yeni gələn müəllim şagirdlərin ürəyinə yol tapdı.", [("ürəyinə yol tapmaq", "sevgi")], False),
        ("Bağban əlini tikanlı koldan geri çəkdi.", [], True),
        ("Səhər tezdən kəndin bütün sakinləri meydana toplaşdı.", [], False),
    ],
    11: [
        ("Rəqib komanda ilə dil tapa bilməyən məşqçi sonda yarışda iştirakdan əl çəkməli oldu.",
         [("dil tapmaq", "anlaş"), ("əl çəkmək", "imtina")], False),
        ("Kimsəsiz qocanın halına ürəyi yanan qonşular ona tez-tez baş çəkirdilər.",
         [("ürəyi yanmaq", "rəhm"), ("baş çəkmək", "ziyarət")], False),
        ("Başqasının malına göz dikən adam tezliklə hamının gözündən düşər.", [("göz dikmək", "tamah"), ("gözündən düşmək", "hörmət")], False),
        ("Uzun illərdən sonra doğma yurduna qayıdan şair kəndin girəcəyində göz yaşı tökdü.", [("göz yaşı tökmək", "ağla")], False),
        ("Daşqın xəbəri nazirin qulağına çatan kimi bütün idarələr əl-ayağa düşdü.", [("qulağına çatmaq", "xəbər"), ("əl-ayağa düşmək", "tələs")], False),
        ("Vədlərinə heç kimin gözü su içməyən namizəd seçiciləri dilə tutmağa çalışırdı.", [("gözü su içməmək", "inanma"), ("dilə tutmaq", "razı")], False),
        ("Professor mürəkkəb nəzəriyyəni tələbələrə elə başa saldı ki, hamı onu asanlıqla mənimsədi.", [("başa salmaq", "izah")], False),
        ("Gənc ixtiraçı arzusuna çatmağa can atır, durmadan laboratoriyada çalışırdı.", [("can atmaq", "istə")], False),
        ("Şagirdlərinin ürəyinə yol tapan müəllim valideynlərlə də tez dil tapdı.", [("ürəyinə yol tapmaq", "sevgi"), ("dil tapmaq", "anlaş")], False),
        ("Uzun müzakirələrdən sonra iki qonşu dövlətin rəhbərləri ortaq dil tapdılar.", [("ortaq dil tapmaq", "anlaş")], False),
        ("Usta ehtiyatla əlini qızmış dəmirdən çəkdi və alətlərini yerə qoydu.", [], True),
        ("Yeni açılmış muzeyin zallarında qədim əlyazmalar nümayiş etdirilirdi.", [], False),
    ],
}

NEW_CX = {
    11: [
        ("Yağış saatlarla yağdı, lakin çayın suyu daşmadı.", TS, "bağlayıcılı", "lakin", None, 2),
        ("Külək güclənirdi, dalğalar sahilə çırpılırdı, qağayılar isə qayalıqlarda gizlənmişdi.", TS, "bağlayıcılı", "isə", None, 3),
        ("Ya bu gün tapşırığı bitirəcəyik, ya da sabah müəllimə izahat verməli olacağıq.", TS, "bağlayıcılı", "ya", None, 2),
        ("Müəllim xəbər verdi ki, növbəti həftə elmi konfrans keçiriləcək.", TB, "tamamlıq", "ki", "sonra", 2),
        ("Əgər layihə vaxtında təsdiqlənsə, tikinti işləri yazda başlayacaq.", TB, "şərt", "əgər", "əvvəl", 2),
        ("Turistlər muzeyə gec çatdılar, çünki yolda güclü tıxac var idi.", TB, "səbəb", "çünki", "sonra", 2),
        ("Elə ki günəş çıxdı, kəndlilər tarlaya yollandılar.", TB, "zaman", "elə ki", "əvvəl", 2),
        ("Hərçənd yol uzun idi, səyyahlar dayanmadan irəlilədilər.", TB, "güzəşt", "hərçənd", "əvvəl", 2),
        ("Nə qədər çox oxusan, bir o qədər çox biləcəksən.", TB, "kəmiyyət", "nə qədər", "əvvəl", 2),
        ("Gənc alimin məqsədi bu idi ki, kəşfi xalqın rifahına xidmət etsin.", TB, "xəbər", "ki", "sonra", 2),
        ("Elə bir gün gələcək ki, bu səhra yaşıl bağa çevriləcək.", TB, "təyin", "ki", "sonra", 2),
        ("Şəhər kitabxanasının yeni binası açılandan sonra oxucuların sayı xeyli artdı.", SD, "feili bağlama tərkibi", None, None, 1),
        ("Konfransa gələn alimlər həm məruzələri dinləyir, həm də müzakirələrdə fəal iştirak edirdilər.", SD, "həmcins xəbərlər", "həm", None, 1),
    ],
}


def _conf_ok(groups, grp):
    return not (set(groups) & CONF.get(grp, set()))


def id_meaning(r, g):
    pool = az_lex._ipool(g)
    tgt = r.choice([x for x in pool if x.idioms])
    grp = r.choice(tgt.groups)
    # mənaca yaxın qrupları olan cümlələr distraktor ola bilməz
    pool = [x for x in pool if x is tgt or grp in x.groups or _conf_ok(x.groups, grp)]
    conds = [lambda x, grp=grp: grp in x.groups]
    txt = f"«{GROUPS[grp]}» mənasında frazeoloji birləşmə işlənib"
    if g != 9:
        if len(tgt.idioms) == 2:
            conds.append(lambda x: len(x.idioms) == 2)
            txt += ", cümlədə daha bir frazeologizm var"
        else:
            conds.append(lambda x: len(x.idioms) == 1)
            txt += " və cümlədə başqa frazeologizm yoxdur"
    if g == 11:
        other = [gg for gg in tgt.groups if gg != grp]
        if other:
            conds.append(lambda x, o=other[0]: o in x.groups)
            txt += f" (ikincisi «{GROUPS[other[0]]}» mənasındadır)"
    res = near_miss(r, pool, conds, lambda x: x.text)
    if not res:
        return None
    opts, ok, ans = res
    return dict(t=f"Hansı cümlədə {txt}?", opts=opts, ok=ok, diff=dlevel(len(conds) + 1),
                e="Cümlədəki frazeologizmlər: " + "; ".join(f"«{i}» — {GROUPS[gg]}" for i, gg in ans.idioms) + ".")


def id_label(r, g):
    """Cümlə + göstərilmiş məna. Səhv məna kimi frazeologizmin öz mənasına yaxın qruplar göstərilmir."""
    pool = [x for x in az_lex._ipool(g) if x.idioms]
    items = []
    for x in pool:
        for idm, grp in x.idioms:
            labs = [k for k in GROUPS if k != grp and k not in CONF.get(grp, set())]
            for lab in r.sample(labs, 3) + [grp]:
                items.append((x, idm, lab))
    conds = [lambda it: dict((i, gg) for i, gg in it[0].idioms)[it[1]] == it[2]]
    if g == 11:
        conds.append(lambda it: len(it[0].idioms) == 2)
    rend = lambda it: f"{it[0].text} («{it[1]}» — {GROUPS[it[2]]})"
    res = near_miss(r, items, conds, rend)
    if not res:
        return None
    opts, ok, ans = res
    t = "Hansı variantda cümlədəki frazeoloji birləşmənin mənası düzgün izah olunub"
    if g == 11:
        t += " və həmin cümlədə iki frazeologizm işlənib"
    return dict(t=t + "?", opts=opts, ok=ok, diff=dlevel(len(conds) + 1), e=f"«{ans[1]}» — {GROUPS[ans[2]]}.")


def install(all_topics):
    """Materialı əlavə edir və frazeologizm şablonlarını yeniləyir (all_topics = q_az.ALL)."""
    GROUPS.update(NEW_GROUPS)
    for g, rows in NEW_ID.items():
        old = {x[0] for x in az_lex.ID[g]}
        az_lex.ID[g].extend(x for x in rows if x[0] not in old)
    for g, rows in NEW_CX.items():
        old = {x[0] for x in az_synt.CX[g]}
        az_synt.CX[g].extend(x for x in rows if x[0] not in old)
    az_synt._punct_pool.cache_clear()
    for g in (9, 10, 11):
        all_topics["aze-idiom"][g] = [id_meaning, az_lex.id_literal, id_label]
