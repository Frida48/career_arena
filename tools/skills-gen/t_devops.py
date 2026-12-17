"""Cloud və DevOps: hesablama sualları (SLA, cron, semver, ölçəkləmə, rolling update, HPA, backoff, ölçü vahidləri)
Python-da dəqiq hesablanır; cron üçün dəqiqə-dəqiqə tam sayma aparılır. Qalanları bilik sualları."""
import datetime as dt
import math

from skcore import Bad, mcqs


def fmt(x):
    if isinstance(x, float):
        if x.is_integer():
            return str(int(x))
        s = f"{x:.2f}".rstrip("0").rstrip(".")
        if abs(float(s) - x) > 1e-9:
            raise Bad  # ikidən çox onluq rəqəm tələb edən cavablar atılır
        return s
    return str(x)


def mcq(t, a, d, why="", code=None, lang=None):
    a = fmt(a)
    d = [x for x in dict.fromkeys(fmt(v) if isinstance(v, (int, float)) else str(v) for v in d) if x != a]
    if len(d) < 4:
        raise Bad
    return dict(kind="mcq", t=t, a=a, d=d[:4], why=why, code=code, lang=lang)


def op(t, ans, why="", code=None, lang=None):
    ans = fmt(ans)
    if not ans or len(ans) > 24 or "," in ans:
        raise Bad
    return dict(kind="open", t=t, ans=ans, why=why, code=code, lang=lang)


def Q(t, a, d, why, closed, code=None, lang=None):
    return mcq(t, a, d, why, code, lang) if closed else op(t, a, why, code, lang)


def near(a, *extra):
    if isinstance(a, float) and not a.is_integer():
        return [round(a * 2, 2), round(a / 2, 2), round(a * 10, 2), round(a / 10, 2), *extra]
    a = int(a)
    return [a + 1, a - 1, a * 2, a + 10, max(a // 2, 0), *extra]


# ---------------- cron ----------------
def cron_field(s, lo, hi):
    out = set()
    for part in s.split(","):
        step = 1
        if "/" in part:
            part, st = part.split("/")
            step = int(st)
        if part == "*":
            a, b = lo, hi
        elif "-" in part:
            a, b = map(int, part.split("-"))
        else:
            a = b = int(part)
            if step != 1:
                b = hi
        out |= set(range(a, b + 1, step))
    return out


def cron_match(expr, t):
    m, h, dom, mon, dow = expr.split()
    M, H, D, MO, W = cron_field(m, 0, 59), cron_field(h, 0, 23), cron_field(dom, 1, 31), cron_field(mon, 1, 12), cron_field(dow, 0, 6)
    wd = (t.weekday() + 1) % 7  # cron: 0 = bazar
    if t.minute not in M or t.hour not in H or t.month not in MO:
        return False
    # standart cron: gün və həftə günü ikisi də məhdudlaşdırılıbsa — VƏ YA
    if dom != "*" and dow != "*":
        return t.day in D or wd in W
    return t.day in D and wd in W


def cron_count(expr, start, minutes):
    return sum(cron_match(expr, start + dt.timedelta(minutes=i)) for i in range(minutes))


def cron_next(expr, t):
    t = t.replace(second=0) + dt.timedelta(minutes=1)
    for _ in range(60 * 24 * 40):
        if cron_match(expr, t):
            return t
        t += dt.timedelta(minutes=1)
    raise Bad


DAYS = ["bazar ertəsi", "çərşənbə axşamı", "çərşənbə", "cümə axşamı", "cümə", "şənbə", "bazar"]


# ---------------- semver ----------------
def sv(s):
    return tuple(int(x) for x in s.split("."))


def caret(base, v):
    b, x = sv(base), sv(v)
    if x < b:
        return False
    if b[0] > 0:
        return x[0] == b[0]
    if b[1] > 0:
        return x[0] == 0 and x[1] == b[1]
    return x == b


def tilde(base, v):
    b, x = sv(base), sv(v)
    return x >= b and x[:2] == b[:2]


def rand_ver(r, major=None):
    return f"{r.randint(0, 3) if major is None else major}.{r.randint(0, 12)}.{r.randint(0, 20)}"


# ======================= BAŞLANĞIC =======================
def b_sla(r, closed=True):
    p = r.choice(["99", "99.5", "99.9", "99.95", "99.99"])
    per = r.choice([("gün", 1440), ("həftə", 10080), ("30 günlük ay", 43200), ("il (365 gün)", 525600)])
    mins = per[1] * (100 - float(p)) / 100
    mins = round(mins, 6)
    if abs(mins * 100 - round(mins * 100)) > 1e-6:
        raise Bad
    mins = round(mins, 2)
    t = f"Xidmətin SLA-sı {p}% əlçatanlıqdır. Bir {per[0]} ərzində icazə verilən maksimum dayanma müddəti neçə dəqiqədir?"
    return Q(t, mins, near(mins, round(per[1] * float(p) / 100, 2)), "İcazə verilən dayanma = müddət × (100% − SLA%).", closed)


def b_units(r, closed=True):
    k = r.randint(0, 3)
    n = r.choice([2, 4, 5, 8, 16, 10, 3])
    if k == 0:
        t, a, w = f"{n} GiB neçə MiB-dır?", n * 1024, "1 GiB = 1024 MiB (ikilik vahidlər)."
    elif k == 1:
        t, a, w = f"{n} GB neçə MB-dır? (onluq vahidlər)", n * 1000, "1 GB = 1000 MB (onluq SI vahidləri)."
    elif k == 2:
        t, a, w = f"{n * 8} Mbit/s sürətli kanal ilə saniyədə ən çox neçə MB (megabayt) məlumat ötürülür?", n, "1 bayt = 8 bit, ona görə Mbit/s ÷ 8 = MB/s."
    else:
        t, a, w = f"{n} TiB neçə GiB-dır?", n * 1024, "1 TiB = 1024 GiB."
    return Q(t, a, near(a, n * 1000 if k != 1 else n * 1024, n * 8), w, closed)


def b_cost(r, closed=True):
    price = r.choice([0.05, 0.1, 0.2, 0.25, 0.5])
    n = r.randint(2, 6)
    h = r.choice([24, 100, 200, 720])
    a = round(price * n * h, 2)
    t = f"Bir virtual maşının saatlıq qiyməti {fmt(price)} $-dır. {n} maşın {h} saat işləyərsə, ümumi xərc neçə $ olar?"
    return Q(t, a, near(a, round(price * h, 2), round(price * n, 2)), "Xərc = saatlıq qiymət × maşın sayı × saat.", closed)


def b_cron_daily(r, closed=True):
    k = r.randint(0, 3)
    if k == 0:
        n = r.choice([5, 10, 15, 20, 30]); expr = f"*/{n} * * * *"
    elif k == 1:
        n = r.choice([2, 3, 4, 6, 8]); expr = f"0 */{n} * * *"
    elif k == 2:
        a, b = sorted(r.sample(range(6, 22), 2)); expr = f"{r.choice([0, 15, 30])} {a}-{b} * * *"
    else:
        expr = f"{r.choice([0, 30])},{r.choice([15, 45])} {r.choice(['9', '9,18', '8-10'])} * * *"
    day = dt.datetime(2026, 3, 10)
    a = cron_count(expr, day, 1440)
    t = "Bu cron ifadəsinə görə tapşırıq bir gün (00:00–23:59) ərzində neçə dəfə işə düşür?"
    return Q(t, a, near(a, 24, 1440 // max(a, 1) if a else 7), "Cron sahələri: dəqiqə saat ayın-günü ay həftənin-günü; */n — hər n vahiddən bir, a-b — aralıq (hər iki uc daxil).", closed, expr, "bash")


def b_ceil(r, closed=True):
    rps = r.randint(12, 95) * 100
    per = r.choice([300, 400, 500, 750, 1000])
    a = math.ceil(rps / per)
    if rps % per == 0:
        raise Bad
    t = f"Sistemə saniyədə {rps} sorğu gəlir, bir server saniyədə ən çox {per} sorğu emal edir. Ən azı neçə server lazımdır?"
    return Q(t, a, [a - 1, a + 1, rps // per - 1 if rps // per > 1 else a + 2, a * 2], "Lazımi say = ⌈yük ÷ bir serverin tutumu⌉ — yuxarı yuvarlaqlaşdırılır.", closed)


# ======================= ORTA =======================
def m_cron_next(r, closed=True):
    exprs = ["0 9 * * 1-5", "30 2 * * *", "0 */6 * * *", "15 10 * * 1", "0 0 1 * *", "45 23 * * 5", "0 8,20 * * *", "*/20 9-11 * * *", "0 12 * * 6,0"]
    expr = r.choice(exprs)
    start = dt.datetime(2026, 3, r.randint(1, 28), r.randint(0, 23), r.choice([0, 10, 25, 40, 55]))
    nx = cron_next(expr, start)
    if (nx - start).days >= 7:
        raise Bad
    t = f"Hazırkı vaxt: {start:%Y-%m-%d %H:%M}, {DAYS[start.weekday()]}. Bu cron ifadəsinə görə tapşırıq növbəti dəfə nə vaxt işə düşəcək? (YYYY-MM-DD HH:MM)"
    a = f"{nx:%Y-%m-%d %H:%M}"
    d = [f"{x:%Y-%m-%d %H:%M}" for x in (nx + dt.timedelta(days=1), nx - dt.timedelta(days=1), nx + dt.timedelta(hours=1), cron_next(expr, nx), nx + dt.timedelta(minutes=30)) if x > start]
    return Q(t, a, d, "Cron vaxtı sahə-sahə uyğunlaşdırılır: 1-5 — bazar ertəsi–cümə, 0 — bazar.", closed, expr, "bash")


def m_cron_week(r, closed=True):
    expr = r.choice([f"0 {r.randint(6, 20)} * * 1-5", f"*/30 {r.randint(8, 12)}-{r.randint(13, 18)} * * 1-5", f"0 */{r.choice([2, 3, 4])} * * 6,0",
                     f"{r.choice([0, 30])} {r.randint(0, 23)} * * *", f"0 9,17 * * {r.choice(['1', '1-3', '2,4'])}"])
    a = cron_count(expr, dt.datetime(2026, 3, 2), 7 * 1440)  # 2 mart 2026 — bazar ertəsi
    t = "Bu cron ifadəsinə görə tapşırıq bir həftə (bazar ertəsi 00:00 – bazar 23:59) ərzində neçə dəfə işə düşür?"
    return Q(t, a, near(a, 7, 5), "1-5 — iş günləri (bazar ertəsi–cümə), 6,0 — şənbə və bazar.", closed, expr, "bash")


def m_semver_caret(r, closed=True):
    major = r.randint(1, 4)
    base = f"{major}.{r.randint(1, 9)}.{r.randint(0, 9)}"
    kind = r.choice(["^", "~"])
    pool = set()
    while len(pool) < 9:
        b = sv(base)
        pool.add(r.choice([f"{b[0]}.{b[1]}.{b[2] + r.randint(1, 9)}", f"{b[0]}.{b[1] + r.randint(1, 5)}.{r.randint(0, 9)}", f"{b[0] + 1}.0.{r.randint(0, 3)}",
                           f"{b[0]}.{max(b[1] - 1, 0)}.{r.randint(0, 20)}", f"{b[0] - 1}.{r.randint(0, 9)}.0"]))
    ok = [v for v in pool if (caret if kind == "^" else tilde)(base, v)]
    bad = [v for v in pool if v not in ok]
    if not ok or len(bad) < 4:
        raise Bad
    a = max(ok, key=sv)
    t = f'package.json-da asılılıq "{kind}{base}" kimi yazılıb. Aşağıdakılardan hansı bu aralığa uyğun olan ƏN YÜKSƏK versiyadır?' if closed else \
        f'"{kind}{base}" aralığına uyğun olan ən yüksək versiya hansıdır? Mövcud versiyalar: {", ".join(sorted(pool, key=sv))}'
    return Q(t, a, bad, "^ — əsas (major) versiya dəyişmədən yeniləmələrə icazə verir; ~ — yalnız patch yeniləmələrinə (minor sabit).", closed)


def m_semver_cmp(r, closed=True):
    vs = list({rand_ver(r) for _ in range(6)})
    if len(vs) < 5:
        raise Bad
    vs = vs[:5]
    k = r.choice(["ən yüksək", "ən aşağı"])
    a = (max if k == "ən yüksək" else min)(vs, key=sv)
    t = f"Semantik versiyalama (SemVer) qaydasına görə bu versiyalardan hansı {k}dır?" + ("" if closed else " Versiyalar: " + " ".join(vs))
    return Q(t, a, [v for v in vs if v != a], "Versiyalar MAJOR.MINOR.PATCH hissələri ədəd kimi soldan sağa müqayisə olunur (1.10.0 > 1.9.5).", closed)


def m_rolling(r, closed=True):
    n = r.randint(3, 20)
    surge = r.choice(["1", "2", "25%", "50%"])
    unav = r.choice(["0", "1", "25%", "50%"])
    s = math.ceil(n * int(surge[:-1]) / 100) if surge.endswith("%") else int(surge)
    u = math.floor(n * int(unav[:-1]) / 100) if unav.endswith("%") else int(unav)
    if s == 0 and u == 0:
        raise Bad
    k = r.randint(0, 1)
    code = f"replicas: {n}\nstrategy:\n  type: RollingUpdate\n  rollingUpdate:\n    maxSurge: {surge}\n    maxUnavailable: {unav}"
    if k == 0:
        t, a = "Yeniləmə zamanı eyni anda ən çox neçə pod mövcud ola bilər?", n + s
    else:
        t, a = "Yeniləmə zamanı ən azı neçə pod əlçatan (available) qalmalıdır?", n - u
    return Q(t, a, near(a, n, n + u, n - s), "maxSurge faizlə verildikdə yuxarı, maxUnavailable faizlə verildikdə aşağı yuvarlaqlaşdırılır; maksimum = replicas + surge, minimum = replicas − unavailable.", closed, code, "yaml")


def m_backoff(r, closed=True):
    base = r.choice([1, 2, 3, 5])
    f = r.choice([2, 3])
    n = r.randint(3, 6)
    delays = [base * f ** i for i in range(n)]
    k = r.randint(0, 1)
    if k == 0:
        t, a = f"Uğursuz sorğu eksponensial gözləmə ilə təkrarlanır: ilk gözləmə {base} san, hər dəfə {f} dəfə artır. {n}-ci təkrardan əvvəl neçə saniyə gözlənilir?", delays[-1]
    else:
        t, a = f"Uğursuz sorğu eksponensial gözləmə ilə təkrarlanır: ilk gözləmə {base} san, hər dəfə {f} dəfə artır. {n} təkrarın hamısından əvvəl cəmi neçə saniyə gözlənilir?", sum(delays)
    return Q(t, a, near(a, delays[-1] if k else sum(delays), base * f ** n), "n-ci gözləmə = ilk × artım^(n−1); cəm həndəsi silsilənin cəmidir.", closed)


# ======================= İRƏLİ =======================
def a_hpa(r, closed=True):
    cur = r.randint(2, 10)
    target = r.choice([50, 60, 70, 75, 80])
    m = r.randint(20, 150)
    a = math.ceil(cur * m / target)
    mx = r.choice([10, 15, 20])
    a = min(max(a, 1), mx)
    if abs(m / target - 1) <= 0.1:
        raise Bad  # 10% tolerantlıq daxilində HPA dəyişmir — sual qarışıq olmasın
    code = f"minReplicas: 1\nmaxReplicas: {mx}\ntarget averageUtilization: {target}%\n\n# hazırda: {cur} pod, orta CPU istifadəsi {m}%"
    t = "HorizontalPodAutoscaler düsturuna görə istənilən pod sayı neçə olacaq?"
    return Q(t, a, near(a, cur, math.floor(cur * m / target) or 2, mx), "istənilən = ⌈cari × cari_metrika ÷ hədəf⌉, nəticə min/max aralığı ilə məhdudlaşdırılır.", closed, code, "yaml")


def a_serial(r, closed=True):
    ps = [r.choice([99, 99.5, 99.9, 98, 95, 90]) for _ in range(r.randint(2, 3))]
    k = r.randint(0, 1)
    if k == 0:
        v = 100.0
        for p in ps:
            v *= p / 100
        t = f"Sorğu ardıcıl olaraq {len(ps)} komponentdən keçir (əlçatanlıqları: {', '.join(fmt(float(p)) + '%' for p in ps)}). Sistemin ümumi əlçatanlığı neçə faizdir? (2 onluq rəqəmə yuvarlaqlaşdırın)"
        why = "Ardıcıl komponentlərdə əlçatanlıqlar vurulur."
    else:
        p = ps[0]
        n = r.randint(2, 3)
        v = 100 * (1 - (1 - p / 100) ** n)
        t = f"Əlçatanlığı {fmt(float(p))}% olan {n} eyni server paralel (biri işləsə kifayətdir) işləyir. Sistemin əlçatanlığı neçə faizdir? (2 onluq rəqəmə yuvarlaqlaşdırın)"
        why = "Paralel ehtiyatda: 1 − (1 − p)^n."
    a = round(v + 1e-12, 2)
    if a >= 100:
        raise Bad
    return Q(t, a, [round(a - 0.5, 2), round(a + 0.3, 2), round(min(ps), 2), round(sum(ps) / len(ps), 2), round(a - 1, 2)], why, closed)


def a_rpo(r, closed=True):
    every = r.choice([1, 2, 4, 6, 12, 24])
    start = r.randint(0, every - 1) if every > 1 else 0
    fail_h, fail_m = r.randint(0, 23), r.choice([0, 15, 30, 45])
    times = [h for h in range(24) if (h - start) % every == 0]
    last = max([h for h in times if h * 60 <= fail_h * 60 + fail_m], default=None)
    if last is None:
        raise Bad
    lost = fail_h * 60 + fail_m - last * 60
    if lost == 0:
        raise Bad
    code = f"Ehtiyat nüsxə: hər {every} saatdan bir, {start:02d}:00-dan başlayaraq (gün ərzində)\nQəza vaxtı: {fail_h:02d}:{fail_m:02d}"
    t = "Son ehtiyat nüsxədən bərpa edilərsə, neçə dəqiqəlik məlumat itəcək?"
    return Q(t, lost, near(lost, every * 60, lost + 60), "İtirilən məlumat = qəza vaxtı − son uğurlu ehtiyat nüsxənin vaxtı (RPO bunun icazə verilən maksimumudur).", closed, code)


def a_error_budget(r, closed=True):
    slo = r.choice(["99", "99.5", "99.9"])
    req = r.choice([100000, 200000, 500000, 1000000, 2000000])
    budget = round(req * (100 - float(slo)) / 100)
    used = r.randint(1, budget)
    k = r.randint(0, 1)
    if k == 0:
        t, a = f"SLO: sorğuların {slo}%-i uğurlu olmalıdır. Ay ərzində {req} sorğu gözlənilir. Ayın xəta büdcəsi neçə uğursuz sorğudur?", budget
    else:
        t, a = f"SLO: sorğuların {slo}%-i uğurlu olmalıdır. Ay ərzində {req} sorğu gözlənilir və artıq {used} sorğu uğursuz olub. Xəta büdcəsindən neçə sorğu qalıb?", budget - used
    return Q(t, a, near(a, budget, req - budget), "Xəta büdcəsi = ümumi sorğu × (100% − SLO%).", closed)


def a_cidr_vpc(r, closed=True):
    vpc = r.choice([16, 18, 20])
    sub = r.choice([20, 22, 24, 26])
    if sub <= vpc:
        raise Bad
    k = r.randint(0, 1)
    if k == 0:
        t, a = f"/{vpc} VPC şəbəkəsini /{sub} alt şəbəkələrə bölsək, neçə alt şəbəkə alınar?", 2 ** (sub - vpc)
    else:
        t, a = f"AWS hər alt şəbəkədə 5 IP ünvanını rezerv edir. /{sub} alt şəbəkəsində neçə IP ünvanı resurslara verilə bilər?", 2 ** (32 - sub) - 5
    return Q(t, a, near(a, 2 ** (32 - sub) - 2, 2 ** (sub - vpc + 1)), "Alt şəbəkə sayı = 2^(yeni prefiks − köhnə prefiks); ünvan sayı = 2^(32 − prefiks).", closed)


def tpl(f, **kw):
    return lambda r: f(r, **kw)


def pair(*items):
    c, o = [], []
    for n, f in items:
        c.append((n, f)); o.append((n, tpl(f, closed=False)))
    return c, o


K_BEGIN = mcqs([
    ("CI/CD-də «CI» nə deməkdir?", "Continuous Integration — kod dəyişikliklərinin tez-tez birləşdirilib avtomatik yoxlanması", ["Cloud Infrastructure", "Code Inspection", "Container Isolation", "Central Instance"]),
    ("IaaS, PaaS, SaaS modellərindən hansında istifadəçi yalnız hazır proqramı istifadə edir?", "SaaS", ["IaaS", "PaaS", "FaaS", "DaaS"]),
    ("Infrastructure as Code (IaC) aləti hansıdır?", "Terraform", ["Jira", "Slack", "Figma", "Postman"]),
    ("Yükü bir neçə server arasında bölüşdürən komponent necə adlanır?", "load balancer", ["firewall", "DNS resolver", "proxy cache", "bastion"]),
    ("Şaquli ölçəkləmə (vertical scaling) nədir?", "mövcud serverin resurslarını (CPU, RAM) artırmaq", ["server sayını artırmaq", "verilənlər bazasını bölmək", "kodu optimallaşdırmaq", "CDN əlavə etmək"]),
    ("Üfüqi ölçəkləmə (horizontal scaling) nədir?", "eyni xidmətin daha çox nüsxəsini (serverini) əlavə etmək", ["bir serverə daha çox RAM əlavə etmək", "diski böyütmək", "prosessoru dəyişmək", "trafiki bloklamaq"]),
    ("Statik faylları istifadəçiyə yaxın serverlərdən paylayan xidmət necə adlanır?", "CDN", ["VPN", "DNS", "NAT", "VPC"]),
    ("Kubernetes-də ən kiçik yerləşdirmə vahidi nədir?", "Pod", ["Node", "Cluster", "Service", "Namespace"]),
    ("Serverless (məs. AWS Lambda) modelində nə üçün ödəniş edilir?", "əsasən funksiyanın faktiki icra vaxtı və çağırış sayı üçün", ["daima işləyən server üçün", "yalnız disk üçün", "sabit aylıq lisenziya üçün", "heç nə ödənilmir"]),
    ("Cron ifadəsində ilk sahə nəyi göstərir?", "dəqiqə", ["saat", "saniyə", "həftənin günü", "ay"]),
])
K_MID = mcqs([
    ("Blue-green deployment nədir?", "iki eyni mühit saxlanılır, trafik köhnədən yeniyə bir anda keçirilir", ["yalnız gecə deploy etmək", "kodu iki filiala bölmək", "serverləri rəngə görə qruplaşdırmaq", "testləri iki dəfə işlətmək"]),
    ("Canary release nədir?", "yeni versiya əvvəlcə istifadəçilərin kiçik hissəsinə təqdim olunur", ["bütün serverlər eyni anda yenilənir", "yalnız test mühitində saxlanılır", "versiya geri qaytarılır", "trafik tamamilə dayandırılır"]),
    ("Kubernetes Service obyekti nə edir?", "dəyişən podlar qrupuna sabit şəbəkə ünvanı və yük bölüşdürməsi verir", ["image qurur", "konteynerləri silir", "sirləri şifrələyir", "nodları yeniləyir"]),
    ("Sirləri (parol, API açarı) CI/CD-də saxlamaq üçün düzgün yer hansıdır?", "CI sisteminin secret store-u və ya secrets manager", ["repozitoriyadakı .env faylı", "README faylı", "commit mesajı", "build logları"]),
    ("Observability-nin üç əsas sütunu hansılardır?", "loglar, metrikalar, trace-lər", ["CPU, RAM, disk", "dev, test, prod", "build, test, deploy", "DNS, HTTP, TLS"]),
    ("Prometheus əsasən nə üçün istifadə olunur?", "metrikaları toplamaq və sorğulamaq üçün", ["kod yazmaq üçün", "image saxlamaq üçün", "DNS idarəsi üçün", "e-poçt göndərmək üçün"]),
    ("Terraform-da plan əmri nə edir?", "infrastrukturda ediləcək dəyişiklikləri tətbiq etmədən göstərir", ["dəyişiklikləri dərhal tətbiq edir", "bütün resursları silir", "state faylını silir", "provayderi yeniləyir"]),
    ("Kubernetes-də ConfigMap nə üçündür?", "konfiqurasiya məlumatını konteyner image-indən ayrı saxlamaq üçün", ["parolları şifrələmək üçün", "pod sayını artırmaq üçün", "node əlavə etmək üçün", "image qurmaq üçün"]),
    ("RTO nəyi göstərir?", "qəzadan sonra xidmətin bərpası üçün icazə verilən maksimum vaxtı", ["itirilə biləcək məlumatın maksimum həcmini", "ehtiyat nüsxənin ölçüsünü", "serverin işləmə müddətini", "şəbəkə gecikməsini"]),
])
K_ADV = mcqs([
    ("GitOps yanaşmasının əsas prinsipi nədir?", "istənilən infrastruktur vəziyyəti Git-də saxlanılır və agent klasteri ona avtomatik uyğunlaşdırır", ["deploy yalnız əl ilə edilir", "Git yalnız sənədlər üçün istifadə olunur", "kod birbaşa serverdə redaktə olunur", "CI tamamilə söndürülür"]),
    ("Terraform state faylı komandada necə saxlanılmalıdır?", "kilidləmə (locking) dəstəkləyən uzaq backend-də (məs. S3 + DynamoDB)", ["hər developerin kompüterində ayrıca", "Git repozitoriyasında açıq şəkildə", "e-poçtla paylaşılaraq", "saxlanılmamalıdır"]),
    ("Kubernetes-də readinessProbe uğursuz olduqda nə baş verir?", "pod Service-in endpoint siyahısından çıxarılır, amma yenidən başladılmır", ["pod dərhal yenidən başladılır", "node silinir", "deployment geri qaytarılır", "heç nə baş vermir"]),
    ("Kubernetes-də livenessProbe uğursuz olduqda nə baş verir?", "kubelet konteyneri yenidən başladır", ["pod trafiki almağa davam edir və heç nə olmur", "node silinir", "Service silinir", "image yenidən qurulur"]),
    ("Immutable infrastructure nə deməkdir?", "serverlər yerində dəyişdirilmir, yeniləmə üçün yeni nüsxə yaradılıb köhnəsi silinir", ["serverlər heç vaxt yenilənmir", "konfiqurasiya əl ilə dəyişdirilir", "yalnız fiziki serverlər istifadə olunur", "loglar silinmir"]),
    ("Circuit breaker nümunəsi nə üçün istifadə olunur?", "uğursuz asılılığa sorğuları müvəqqəti dayandırıb kaskad çöküşün qarşısını almaq üçün", ["elektrik kəsilməsini idarə etmək üçün", "trafiki şifrələmək üçün", "logları sıxmaq üçün", "DNS-i keşləmək üçün"]),
    ("Prinsip kimi «least privilege» IAM-də nə deməkdir?", "hər istifadəçi və xidmətə yalnız işi üçün lazım olan minimum icazə verilir", ["hamıya admin icazəsi verilir", "icazələr heç vaxt dəyişmir", "yalnız root istifadə olunur", "parolsuz giriş"]),
    ("Kubernetes-də resource requests nəyə təsir edir?", "pod-un hansı noda yerləşdiriləcəyinə (scheduler) və zəmanətli resursa", ["yalnız loglara", "image ölçüsünə", "pod adına", "heç nəyə"]),
])

c, o = pair(("sla", b_sla), ("unit", b_units), ("cost", b_cost), ("cron", b_cron_daily), ("ceil", b_ceil))
BEGIN_C, BEGIN_O = c + K_BEGIN, o
c, o = pair(("cnx", m_cron_next), ("cw", m_cron_week), ("sc", m_semver_caret), ("scmp", m_semver_cmp), ("roll", m_rolling), ("bo", m_backoff))
MID_C, MID_O = c + K_MID, o
c, o = pair(("hpa", a_hpa), ("av", a_serial), ("rpo", a_rpo), ("eb", a_error_budget), ("vpc", a_cidr_vpc), ("roll", m_rolling), ("cnx", m_cron_next))
ADV_C, ADV_O = c + K_ADV, o
LEVELS = {"beginner": (BEGIN_C, BEGIN_O), "intermediate": (MID_C, MID_O), "advanced": (ADV_C, ADV_O)}
