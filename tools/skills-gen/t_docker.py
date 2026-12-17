"""Docker: hesablanan suallar Docker-in sənədləşdirilmiş qaydalarının birbaşa modeli ilə qurulur
(port/volume xəritələnməsi, image adının hissələri, ENTRYPOINT/CMD birləşməsi, WORKDIR yolu, konteyner vəziyyətləri);
echo nəticələri real /bin/echo ilə alınır. Qalanları əl ilə yoxlanmış bilik sualları."""
import posixpath
import subprocess

from skcore import Bad, mcqs

IMAGES = ["nginx", "redis", "postgres", "node", "python", "alpine", "mysql", "httpd", "mongo", "ubuntu"]
WORDS = ["Salam", "dünya", "Bakı", "Docker", "test", "konteyner", "hazır", "start", "v2", "OK"]


def mcq(t, a, d, why="", code=None, lang=None):
    d = [x for x in dict.fromkeys(map(str, d)) if x != str(a)]
    if len(d) < 4:
        raise Bad
    return dict(kind="mcq", t=t, a=str(a), d=d[:4], why=why, code=code, lang=lang)


def op(t, ans, why="", code=None, lang=None):
    ans = str(ans)
    if not ans or len(ans) > 24 or "," in ans or " | " in ans:
        raise Bad
    return dict(kind="open", t=t, ans=ans, why=why, code=code, lang=lang)


def Q(t, a, d, why, closed, code=None, lang=None):
    return mcq(t, a, d, why, code, lang) if closed else op(t, a, why, code, lang)


def echo(args):
    p = subprocess.run(["/bin/echo", *args], capture_output=True, text=True, check=True)
    return p.stdout.rstrip("\n")


def jl(xs):
    return "[" + ", ".join(f'"{x}"' for x in xs) + "]"


# ======================= BAŞLANĞIC =======================
def b_port(r, closed=True):
    h, c = r.choice([8080, 8000, 3000, 5000, 8081, 9090, 8443, 8888, 5433, 6380]), r.choice([80, 443, 3000, 5432, 6379, 8000, 5000, 27017])
    if h == c:
        raise Bad
    img = r.choice(IMAGES)
    code = f"docker run -d -p {h}:{c} {img}"
    k = r.randint(0, 1)
    if k == 0:
        t = "Bu əmrdən sonra xidmətə host (öz kompüteriniz) üzərindən hansı portla müraciət olunur?"
        a, d = h, [c, h + 1, c + 1, 80 if h != 80 and c != 80 else 22, 2375]
    else:
        t = "Bu əmrdə konteynerin daxilində xidmət hansı portu dinləyir?"
        a, d = c, [h, h + 1, c + 1, 2375, 22]
    return Q(t + " (yalnız ədədi yazın)" * (not closed), a, d, "-p HOST:KONTEYNER — solda hostun portu, sağda konteynerin portu yazılır.", closed, code, "bash")


def b_volume(r, closed=True):
    hp = r.choice(["/data/db", "/home/user/site", "/srv/app/logs", "/opt/config", "/var/backups/pg"])
    cp = r.choice(["/var/lib/mysql", "/usr/share/nginx/html", "/app/logs", "/etc/app", "/var/lib/postgresql/data"])
    code = f"docker run -d -v {hp}:{cp} {r.choice(IMAGES)}"
    k = r.randint(0, 1)
    t = ["Konteynerin daxilində yazılan fayllar hostda hansı qovluqda görünəcək?", "Hostdakı qovluq konteynerin daxilində hansı yola qoşulur?"][k]
    a = [hp, cp][k]
    return Q(t, a, [cp if k == 0 else hp, "/var/lib/docker/volumes", "/", "/tmp", posixpath.dirname(a)], "-v HOST_YOLU:KONTEYNER_YOLU — bind mount; sol tərəf host, sağ tərəf konteyner.", closed, code, "bash")


def b_image_tag(r, closed=True):
    reg = r.choice(["", "", "docker.io/", "ghcr.io/", "registry.example.com:5000/"])
    ns = r.choice(["", "library/", "team/", "acme/"])
    name = r.choice(IMAGES + ["api", "web", "worker"])
    tag = r.choice(["", "1.25", "3.12-slim", "latest", "16-alpine", "v2.4.1"])
    ref = f"{reg}{ns}{name}" + (f":{tag}" if tag else "")
    code = f"docker pull {ref}"
    t = "Bu əmrdə hansı teq (tag) yüklənir?"
    a = tag or "latest"
    return Q(t, a, ["latest", "stable", "1.0", name, "default", reg.strip("/").split(":")[-1] or "main"], "Teq iki nöqtədən sonra yazılır; teq göstərilməyəndə «latest» götürülür. Registry ünvanındakı :port teq deyil.", closed, code, "bash")


def b_docker_ps(r, closed=True):
    """Əmrlər ardıcıllığı; vəziyyət sadə modellə izlənir."""
    st, lines = {}, []
    names = r.sample(["web", "db", "cache", "api", "job", "proxy"], 4)
    for n in names:
        k = r.randint(0, 3)
        if k == 0:
            lines.append(f"docker run -d --name {n} nginx"); st[n] = "up"
        elif k == 1:
            lines.append(f"docker run --name {n} alpine echo salam"); st[n] = "exited"
        elif k == 2:
            lines.append(f"docker run --rm alpine echo {n}")
        else:
            lines.append(f"docker create --name {n} redis"); st[n] = "created"
    for _ in range(r.randint(1, 3)):
        live = [n for n in st]
        if not live:
            break
        n = r.choice(live)
        act = r.choice(["stop", "start", "rm"])
        if act == "stop" and st[n] == "up":
            lines.append(f"docker stop {n}"); st[n] = "exited"
        elif act == "start" and st[n] in ("exited", "created") and n not in ("job",):
            # alpine echo konteyneri başladılsa da dərhal bitir; ona görə yalnız nginx/redis başladılır
            if any(l.endswith(f"--name {n} alpine echo salam") for l in lines):
                continue
            lines.append(f"docker start {n}"); st[n] = "up"
        elif act == "rm" and st[n] != "up":
            lines.append(f"docker rm {n}"); del st[n]
    k = r.randint(0, 1)
    cmd = ["docker ps", "docker ps -a"][k]
    a = sum(1 for v in st.values() if v == "up") if k == 0 else len(st)
    code = "\n".join(lines) + f"\n{cmd} | tail -n +2 | wc -l"
    t = "Əmrlər ardıcıl icra olunur (əvvəlcə heç bir konteyner yoxdur). Son əmrin nəticəsi nədir?"
    return Q(t, a, [a + 1, a - 1 if a else 5, a + 2, len(lines), 4], "docker ps yalnız işləyən konteynerləri, docker ps -a dayanmış və yaradılmış (created) konteynerləri də göstərir; --rm ilə işləyən konteyner bitəndə silinir.", closed, code, "bash")


# ======================= ORTA =======================
def m_entry_cmd(r, closed=True):
    w = r.sample(WORDS, 5)
    k = r.randint(0, 4)
    lines = ["FROM alpine"]
    run_args = []
    if k == 0:  # yalnız CMD, arqumentsiz
        lines.append(f'CMD {jl(["echo", w[0], w[1]])}'); argv = ["echo", w[0], w[1]]
    elif k == 1:  # yalnız CMD, run arqumenti CMD-ni əvəz edir
        lines.append(f'CMD {jl(["echo", w[0]])}'); run_args = ["echo", w[2]]; argv = run_args
    elif k == 2:  # ENTRYPOINT + CMD, arqumentsiz
        lines += [f'ENTRYPOINT {jl(["echo", w[0]])}', f'CMD {jl([w[1]])}']; argv = ["echo", w[0], w[1]]
    elif k == 3:  # ENTRYPOINT + CMD, arqument CMD-ni əvəz edir
        lines += [f'ENTRYPOINT {jl(["echo", w[0]])}', f'CMD {jl([w[1]])}']; run_args = [w[2], w[3]]; argv = ["echo", w[0], w[2], w[3]]
    else:  # iki CMD — sonuncu qüvvədədir
        lines += [f'CMD {jl(["echo", w[0]])}', f'CMD {jl(["echo", w[1], w[2]])}']; argv = ["echo", w[1], w[2]]
    a = echo(argv[1:])
    code = "\n".join(lines) + f"\n\n# docker build -t demo .\n# docker run --rm demo{''.join(' ' + x for x in run_args)}"
    t = "Image qurulub konteyner işə salındıqda ekranda nə çap olunacaq?"
    d = [" ".join(x) for x in ([w[0]], [w[0], w[1]], [w[1], w[2]], [w[0], w[2], w[3]], [w[2], w[3]], [w[2]], [w[0], w[1], w[2]])]
    if run_args:
        d.append(" ".join(run_args))
    return Q(t, a, d, "docker run-a verilən arqumentlər CMD-ni əvəz edir və ENTRYPOINT-in sonuna əlavə olunur; bir neçə CMD olduqda yalnız sonuncu qüvvədədir.", closed, code, "dockerfile")


def m_workdir(r, closed=True):
    parts = [r.choice(["/app", "/srv", "/opt/app", "/usr/src"])]
    for _ in range(r.randint(1, 3)):
        parts.append(r.choice(["src", "lib", "..", "build", "./bin", "data", "/var/www", "../conf"]))
    p = "/"
    for x in parts:
        p = posixpath.normpath(posixpath.join(p, x))
    code = "FROM alpine\n" + "\n".join(f"WORKDIR {x}" for x in parts) + '\nCMD ["pwd"]'
    t = "Konteyner işə salındıqda pwd nə çap edəcək?"
    d = [parts[-1], parts[0], posixpath.normpath(posixpath.join(parts[0], parts[-1])), "/", posixpath.dirname(p), p + "/" + parts[-1].strip("./")]
    return Q(t, p, d, "Nisbi WORKDIR yolu əvvəlki WORKDIR-ə görə hesablanır; mütləq yol (/ ilə başlayan) əvvəlkini tam əvəz edir.", closed, code, "dockerfile")


def m_env(r, closed=True):
    v1, v2, v3 = r.sample(["dev", "prod", "test", "stage", "local", "qa"], 3)
    k = r.randint(0, 2)
    lines = ["FROM alpine", f"ENV MODE={v1}"]
    if k >= 1:
        lines.append(f"ENV MODE={v2}")
    lines.append('CMD ["sh", "-c", "echo $MODE"]')
    run = "docker run --rm" + (f" -e MODE={v3}" if k == 2 else "") + " demo"
    a = [v1, v2, v3][k]
    code = "\n".join(lines) + f"\n\n# docker build -t demo .\n# {run}"
    return Q("Konteyner işə salındıqda nə çap olunacaq?", a, [v1, v2, v3, "MODE", "$MODE"], "Sonrakı ENV əvvəlkini əvəz edir; docker run -e ilə verilən dəyər image-dəki ENV dəyərindən üstündür.", closed, code, "dockerfile")


def m_ports_multi(r, closed=True):
    specs = r.sample([("8080", "80"), ("5432", "5432"), ("3000", "3000"), ("8443", "443"), ("6380", "6379"), ("9000", "9000")], 3)
    svc = r.choice(["web", "db", "app"])
    target = r.choice(specs)
    code = "services:\n  " + svc + ":\n    image: " + r.choice(IMAGES) + "\n    ports:\n" + "".join(f'      - "{h}:{c}"\n' for h, c in specs)
    t = f"Konteynerdəki {target[1]} portuna hostdan hansı portla müraciət olunur?"
    if [c for h, c in specs].count(target[1]) > 1:
        raise Bad
    return Q(t, target[0], [h for h, c in specs if h != target[0]] + [target[1] if target[1] != target[0] else "80", "2375", "22"], "Compose-da ports elementləri «HOST:KONTEYNER» formasındadır.", closed, code.rstrip(), "yaml")


def m_replicas(r, closed=True):
    n = r.randint(2, 6)
    p = r.choice([8000, 8080, 3000])
    code = f"docker compose up -d --scale worker={n}\ndocker compose ps worker --format '{{{{.Name}}}}' | wc -l"
    return Q("worker xidməti uğurla işə düşürsə, son əmrin nəticəsi nədir?", n, [n + 1, 1, n - 1, n * 2], "--scale XİDMƏT=N həmin xidmətdən N konteyner işə salır.", closed, code, "bash")


# ======================= İRƏLİ =======================
def a_multistage(r, closed=True):
    stages = r.sample(["deps", "build", "test", "runtime", "assets"], 3)
    base = r.sample(["node:20", "golang:1.22", "python:3.12", "alpine:3.20", "gcr.io/distroless/static", "nginx:alpine"], 3)
    target = r.choice([None, stages[0], stages[1], stages[2]])
    lines = []
    for s, b in zip(stages, base):
        lines += [f"FROM {b} AS {s}", "RUN echo ..."]
    code = "\n".join(lines) + "\n\n# docker build " + (f"--target {target} " if target else "") + "-t app ."
    a = base[stages.index(target)] if target else base[-1]
    t = "Yaranan app image-i hansı baza image üzərində qurulub?"
    return Q(t, a, base + ["scratch", "ubuntu:24.04"], "Çoxmərhələli build-də yekun image son FROM mərhələsidir; --target verildikdə build həmin mərhələdə dayanır.", closed, code, "dockerfile")


def a_entry_shell(r, closed=True):
    w = r.sample(WORDS, 3)
    k = r.randint(0, 2)
    if k == 0:
        lines = [f'ENTRYPOINT {jl(["echo", w[0]])}']; argv = [w[0]]; run = f" --entrypoint echo demo {w[1]}"; argv = [w[1]]
    elif k == 1:
        lines = [f'ENTRYPOINT {jl(["echo"])}', f'CMD {jl([w[0], w[1]])}']; run = " demo"; argv = [w[0], w[1]]
    else:
        lines = [f'ENTRYPOINT {jl(["echo", w[0]])}', f'CMD {jl([w[1]])}']; run = f" demo {w[2]}"; argv = [w[0], w[2]]
    a = echo(argv)
    code = "FROM alpine\n" + "\n".join(lines) + f"\n\n# docker build -t demo .\n# docker run --rm{run}"
    d = [" ".join(x) for x in ([w[0]], [w[1]], [w[0], w[1]], [w[1], w[2]], [w[0], w[1], w[2]], [w[2]], [w[0], w[2]])]
    return Q("Konteyner işə salındıqda ekranda nə çap olunacaq?", a, d, "--entrypoint image-dəki ENTRYPOINT-i əvəz edir və CMD-ni də sıfırlayır; run arqumentləri yalnız CMD-ni əvəz edir.", closed, code, "dockerfile")


def a_layers_cache(r, closed=True):
    steps = ["FROM node:20-alpine", "WORKDIR /app", "COPY package.json .", "RUN npm install", "COPY . .", "RUN npm run build", 'CMD ["node", "dist/index.js"]']
    changed = r.choice([("yalnız src/index.ts faylı", 4), ("package.json faylı", 2)])
    first = changed[1]
    code = "\n".join(f"{i + 1}. {s}" for i, s in enumerate(steps))
    t = f"Əvvəlki build keşdə olduğu halda {changed[0]} dəyişdirilib yenidən build edilir. Keşdən istifadə etməyən İLK addım hansı nömrəlidir? (yalnız ədəd)"
    return Q(t, first + 1, [first, first + 2, 1, len(steps)], "Faylları kopyalayan addımın keşi kopyalanan faylların məzmunu dəyişəndə etibarsız olur; ondan sonrakı bütün addımlar yenidən icra olunur.", closed, code, "dockerfile")


def a_limits(r, closed=True):
    m = r.choice([256, 512, 1024, 2048])
    unit = r.choice(["m", "g"]) if m >= 1024 else "m"
    val = f"{m // 1024}g" if unit == "g" else f"{m}m"
    cpus = r.choice(["0.5", "1.5", "2", "0.25"])
    code = f"docker run -d --memory={val} --cpus={cpus} {r.choice(IMAGES)}"
    k = r.randint(0, 1)
    if k == 0:
        return Q("Konteyner ən çox neçə MiB yaddaş istifadə edə bilər? (yalnız ədəd)", m, [m * 2, m // 2, 1000 if m == 1024 else 1024, m + 256], "--memory limitdir: m — MiB, g — GiB (1 GiB = 1024 MiB).", closed, code, "bash")
    c = float(cpus)
    pct = int(c * 100)
    return Q("Konteyner ən çox neçə faiz CPU vaxtı istifadə edə bilər (1 nüvə = 100%)? (yalnız ədəd)", pct, [pct * 2, 100, pct // 2 or 50, pct + 50], "--cpus=N konteynerə N nüvəyə bərabər CPU vaxtı ayırır.", closed, code, "bash")


def tpl(f, **kw):
    return lambda r: f(r, **kw)


def both(name, f):
    return (name, f), (name, tpl(f, closed=False))


def pair(*items):
    c, o = [], []
    for n, f in items:
        x, y = both(n, f)
        c.append(x); o.append(y)
    return c, o


K_BEGIN = mcqs([
    ("Docker image ilə konteyner arasındakı fərq nədir?", "image — şablondur, konteyner — image-dən yaradılmış işləyən nüsxədir", ["eyni şeydir", "konteyner — şablondur, image — işləyən nüsxədir", "image yalnız Windows-da işləyir", "konteyner yalnız buludda işləyir"]),
    ("Dockerfile-dan image qurmaq üçün hansı əmr istifadə olunur?", "docker build", ["docker run", "docker make", "docker create", "docker compile"]),
    ("İşləyən konteynerlərin siyahısını göstərən əmr hansıdır?", "docker ps", ["docker list", "docker images", "docker show", "docker status"]),
    ("Dockerfile-da baza image-i hansı təlimat göstərir?", "FROM", ["BASE", "IMAGE", "USE", "START"]),
    ("docker run -d parametri nə edir?", "konteyneri arxa fonda (detached) işə salır", ["konteyneri silir", "debug rejimini açır", "diski bağlayır", "konteyneri dayandırır"]),
    ("Image-ləri saxlayan və paylaşan xidmət necə adlanır?", "registry (məs. Docker Hub)", ["volume", "network", "daemon", "layer"]),
    ("Konteynerin loglarını göstərən əmr hansıdır?", "docker logs", ["docker show", "docker output", "docker history", "docker events"]),
    ("İşləyən konteynerin içində əmr icra etmək üçün hansı əmr istifadə olunur?", "docker exec", ["docker run", "docker attach --cmd", "docker shell", "docker enter"]),
    ("Dockerfile-da image qurularkən əmr icra edən təlimat hansıdır?", "RUN", ["CMD", "EXEC", "DO", "SHELL"]),
    ("Lokal image-lərin siyahısını göstərən əmr hansıdır?", "docker images", ["docker ps", "docker list images", "docker registry", "docker volumes"]),
])
K_MID = mcqs([
    ("Konteyner silinəndə məlumatın itməməsi üçün nə istifadə olunur?", "volume", ["layer", "tag", "ENTRYPOINT", "healthcheck"]),
    (".dockerignore faylı nə edir?", "build kontekstinə göndərilməyəcək faylları müəyyən edir", ["konteynerdə faylları gizlədir", "image-i registry-yə göndərmir", "logları söndürür", "şəbəkəni bağlayır"]),
    ("COPY ilə ADD arasındakı əsas fərq nədir?", "ADD həm də URL-dən yükləyə və lokal tar arxivini aça bilir", ["COPY yalnız qovluq kopyalayır", "ADD yalnız Windows-da işləyir", "fərq yoxdur", "COPY faylları sıxır"]),
    ("Eyni istifadəçi şəbəkəsindəki (user-defined network) konteynerlər bir-birinə necə müraciət edə bilər?", "konteyner (və ya xidmət) adı ilə", ["yalnız IP ünvanı ilə", "yalnız host portu ilə", "heç cür", "yalnız localhost ilə"]),
    ("docker compose down əmri defolt olaraq nə edir?", "konteynerləri dayandırıb silir və yaratdığı şəbəkələri silir", ["yalnız konteynerləri dayandırır", "image-ləri də silir", "volume-ları həmişə silir", "heç nə silmir"]),
    ("--restart unless-stopped siyasəti nə deməkdir?", "konteyner əl ilə dayandırılmayıbsa, həmişə yenidən başladılır", ["heç vaxt yenidən başladılmır", "yalnız xəta ilə bitəndə başladılır", "yalnız bir dəfə başladılır", "host yenidən başlayanda silinir"]),
    ("EXPOSE təlimatı nə edir?", "konteynerin hansı portu dinlədiyini sənədləşdirir, portu hosta açmır", ["portu avtomatik hosta açır", "firewall qaydası yaradır", "portu bağlayır", "yükü balanslaşdırır"]),
    ("Image-in qatlarının (layer) tarixçəsini göstərən əmr hansıdır?", "docker history", ["docker layers", "docker inspect --layers", "docker log", "docker tree"]),
    ("Compose faylında depends_on nə təmin edir?", "xidmətlərin başlama ardıcıllığını", ["xidmətin tam hazır olmasını həmişə gözləməyi", "eyni şəbəkəni", "port xəritələnməsini", "volume paylaşmasını"]),
])
K_ADV = mcqs([
    ("Çoxmərhələli (multi-stage) build-in əsas faydası nədir?", "yekun image-də yalnız işləmək üçün lazım olan fayllar qalır, ölçü kiçilir", ["build sürətlənmir, amma təhlükəsizlik azalır", "bir neçə konteyner birdən işə düşür", "image avtomatik registry-yə göndərilir", "keş söndürülür"]),
    ("Konteynerdə proseslərin root olmadan işləməsi üçün Dockerfile-da hansı təlimat istifadə olunur?", "USER", ["RUNAS", "NOROOT", "WHOAMI", "ACCOUNT"]),
    ("HEALTHCHECK təlimatı nə edir?", "konteynerin sağlamlığını müntəzəm yoxlayan əmri təyin edir", ["image-i skan edir", "logları təmizləyir", "konteyneri yeniləyir", "şəbəkəni yoxlayır"]),
    ("Konteynerlərin izolyasiyası Linux nüvəsinin hansı imkanlarına əsaslanır?", "namespaces və cgroups", ["virtual maşın hipervizoru", "chroot və cron", "systemd və udev", "iptables və ssh"]),
    ("ENTRYPOINT-in shell formasında (ENTRYPOINT komanda arq) yazılması hansı problemi yaradır?", "proses sh -c altında işləyir, PID 1 olmur və siqnalları (SIGTERM) düzgün almır", ["image böyüyür", "port açılmır", "volume qoşulmur", "heç bir problem yoxdur"]),
    ("BuildKit-də RUN --mount=type=cache nə üçün istifadə olunur?", "build-lər arasında paket keşini saxlamaq üçün", ["host qovluğunu konteynerə qoşmaq üçün", "image-i sıxmaq üçün", "sirləri image-ə yazmaq üçün", "şəbəkəni söndürmək üçün"]),
    ("Sirləri (parol, açar) image-ə yazmamaq üçün ən düzgün yanaşma hansıdır?", "BuildKit secret mount və ya işləmə zamanı secret/mühit vasitəsilə ötürmək", ["ENV ilə Dockerfile-a yazmaq", "ARG ilə yazıb sonra silmək", "COPY ilə kopyalayıb RUN rm ilə silmək", "image adına əlavə etmək"]),
    ("docker run --network host nə edir?", "konteyner hostun şəbəkə stekini birbaşa istifadə edir", ["konteyneri şəbəkəsiz işə salır", "yeni bridge şəbəkə yaradır", "bütün portları bağlayır", "konteyneri başqa hosta köçürür"]),
])
O_ALL = []

c, o = pair(("port", b_port), ("vol", b_volume), ("tag", b_image_tag), ("ps", b_docker_ps))
BEGIN_C, BEGIN_O = c + K_BEGIN, o
c, o = pair(("ec", m_entry_cmd), ("wd", m_workdir), ("env", m_env), ("cps", m_ports_multi), ("sc", m_replicas), ("ps", b_docker_ps))
MID_C, MID_O = c + K_MID, o
c, o = pair(("ms", a_multistage), ("es", a_entry_shell), ("lc", a_layers_cache), ("lim", a_limits), ("ec", m_entry_cmd), ("wd", m_workdir))
ADV_C, ADV_O = c + K_ADV, o
LEVELS = {"beginner": (BEGIN_C, BEGIN_O), "intermediate": (MID_C, MID_O), "advanced": (ADV_C, ADV_O)}
