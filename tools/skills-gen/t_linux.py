"""Linux (Bash): əmrlər təmiz qovluqda real bash ilə icra olunur; cavab skriptin çıxışıdır."""
from skcore import Bad, mcqs

L = "bash"
ASK = "Skript icra olunduqda ekrana nə çıxacaq?"
FRUITS = ["alma", "armud", "nar", "heyva", "gilas", "erik", "uzum", "banan"]
CITIES = ["Baki", "Gence", "Seki", "Quba", "Lenkeran", "Sumqayit"]


def out(code, muts=(), extra=(), why="", ask=ASK):
    return dict(kind="out", lang=L, code=code.strip("\n"), muts=[m.strip("\n") for m in muts], extra=list(extra), why=why, ask=ask)


def fill(code, cands, why="", ask="Skriptin çıxışı «{out}» olması üçün ___ yerinə nə yazılmalıdır?"):
    return dict(kind="fill", lang=L, code=code.strip("\n"), cands=list(cands), why=why, ask=ask)


def mkfile(name, lines):
    return f"printf '%s\\n' {' '.join(lines)} > {name}"


# ======================= BAŞLANĞIC =======================
def b_wc(r):
    xs = r.sample(FRUITS, r.randint(3, 7))
    opt = r.choice(["-l", "-w", "-c"])
    code = f"{mkfile('meyve.txt', xs)}\nwc {opt} < meyve.txt"
    muts = [f"{mkfile('meyve.txt', xs)}\nwc {o} < meyve.txt" for o in ["-l", "-w", "-c"] if o != opt]
    return out(code, muts, why="wc -l sətirləri, -w sözləri, -c baytları (sətir sonu simvolu da daxil) sayır.")


def b_headtail(r):
    xs = r.sample(FRUITS, 6)
    n = r.randint(1, 3)
    cmd = r.choice(["head", "tail"])
    code = f"{mkfile('f.txt', xs)}\n{cmd} -n {n} f.txt | tail -n 1"
    muts = [f"{mkfile('f.txt', xs)}\n{'tail' if cmd == 'head' else 'head'} -n {n} f.txt | tail -n 1", f"{mkfile('f.txt', xs)}\n{cmd} -n {n} f.txt | head -n 1"]
    return out(code, muts)


def b_sort(r):
    xs = r.sample(FRUITS, 5)
    k = r.randint(0, 1)
    code = f"{mkfile('f.txt', xs)}\nsort {'-r ' if k else ''}f.txt | head -n 1"
    muts = [f"{mkfile('f.txt', xs)}\nsort {'' if k else '-r '}f.txt | head -n 1", f"{mkfile('f.txt', xs)}\nhead -n 1 f.txt"]
    return out(code, muts, why="sort sətirləri əlifba sırası ilə, -r isə tərs sıra ilə düzür.")


def b_arith(r):
    a, b, c = r.randint(5, 30), r.randint(2, 9), r.randint(1, 9)
    op = r.choice(["/", "%", "*", "-"])
    code = f"a={a}\nb={b}\necho $(( a {op} b + {c} ))"
    muts = [f"a={a}\nb={b}\necho $(( a {o} b + {c} ))" for o in ["/", "%", "*", "-"] if o != op]
    return out(code, muts, why="$(( )) tam ədəd hesabı aparır: bölmə tam bölmədir.")


def b_files(r):
    n = r.randint(2, 5)
    d = r.randint(1, 3)
    k = r.randint(0, 1)
    code = f"mkdir layihe\ncd layihe\ntouch {' '.join(f'fayl{i}.txt' for i in range(n))}\nmkdir {' '.join(f'qovluq{i}' for i in range(d))}\n"
    code += ["ls | wc -l", "ls -d */ | wc -l"][k]
    return out(code)


def b_echo_append(r):
    a, b = r.randint(1, 4), r.randint(1, 4)
    code = "".join(f"echo sətir{i} >> log.txt\n" for i in range(a)) + "".join(f"echo yeni{i} > log.txt\n" for i in range(1)) + "".join(f"echo son{i} >> log.txt\n" for i in range(b)) + "wc -l < log.txt"
    return out(code, why="> faylın məzmununu silib yenidən yazır, >> isə sonuna əlavə edir.")


def b_chmod(r):
    m = r.choice(["644", "755", "600", "700", "640", "750", "444", "711"])
    code = f"touch skript.sh\nchmod {m} skript.sh\nstat -c %A skript.sh"
    return out(code, why="Hər rəqəm r=4, w=2, x=1 cəmidir: sahib, qrup, digərləri.")


def b_vars(r):
    n = r.choice(["Ali", "Leyla", "Murad"])
    code = f"ad={n}\nsalam=\"Salam $ad\"\necho '$ad' \"$salam\" ${{#ad}}"
    return out(code, why="Tək dırnaq içində dəyişən açılmır, cüt dırnaqda açılır; ${#ad} uzunluqdur.")


def bf_flag(r):
    xs = r.sample(FRUITS, r.randint(3, 6))
    code = f"{mkfile('f.txt', xs)}\nwc ___ < f.txt"
    return fill(code, ["-l", "-w", "-c", "-m", "-L"])


# ======================= ORTA =======================
def m_uniq(r):
    xs = [r.choice(FRUITS[:4]) for _ in range(9)]
    code = f"{mkfile('f.txt', xs)}\nsort f.txt | uniq -c | sort -rn -k1,1 -k2,2 | head -n 1 | awk '{{print $2, $1}}'"
    muts = [f"{mkfile('f.txt', xs)}\nuniq -c f.txt | sort -rn -k1,1 -k2,2 | head -n 1 | awk '{{print $2, $1}}'"]
    return out(code, muts, why="uniq yalnız qonşu təkrarları birləşdirir — ona görə əvvəlcə sort lazımdır.")


def m_cut(r):
    rows = [f"{c},{r.randint(10, 99)},{r.choice(FRUITS)}" for c in r.sample(CITIES, 5)]
    f = r.choice([1, 2, 3])
    k = r.randint(0, 1)
    code = f"{mkfile('d.csv', rows)}\ncut -d, -f{f} d.csv | sort {'-n ' if f == 2 else ''}| {'tail' if k else 'head'} -n 1"
    return out(code)


def m_grep(r):
    xs = r.sample(FRUITS, 7)
    ch = r.choice(["a", "e", "r", "n"])
    opt = r.choice(["-c", "-vc", "-ic"])
    code = f"{mkfile('f.txt', xs)}\ngrep {opt} '{ch}' f.txt"
    muts = [f"{mkfile('f.txt', xs)}\ngrep {o} '{ch}' f.txt" for o in ["-c", "-vc"] if o != opt]
    return out(code, muts, why="grep -c uyğun sətirləri sayır, -v uyğun gəlməyənləri seçir.")


def m_sed(r):
    w = r.choice(["banana", "kitabxana", "alma-armud", "salam dunya"])
    a = r.choice(sorted(set(w) - {" ", "-"}))
    b = r.choice(["X", "_", "0"])
    g = r.choice(["", "g"])
    code = f"echo '{w}' | sed 's/{a}/{b}/{g}'"
    muts = [f"echo '{w}' | sed 's/{a}/{b}/{'g' if not g else ''}'"]
    return out(code, muts, why="s/a/b/ yalnız ilk uyğunluğu, s/a/b/g isə hamısını əvəz edir.")


def m_awk(r):
    rows = [f"{c} {r.randint(10, 99)}" for c in r.sample(CITIES, 5)]
    t = r.randint(30, 80)
    k = r.randint(0, 1)
    code = f"{mkfile('d.txt', [chr(39) + x + chr(39) for x in rows])}\n" + ["awk '{s += $2} END {print s}' d.txt", f"awk '$2 > {t} {{c++}} END {{print c+0}}' d.txt"][k]
    return out(code, why="awk hər sətri sahələrə ($1, $2, ...) bölür; END bloku sonda işləyir.")


def m_param(r):
    f = r.choice(["arxiv.tar.gz", "hesabat.pdf", "/home/ali/foto.jpg", "kod.min.js"])
    k = r.randint(0, 3)
    e = ["${f%.*}", "${f%%.*}", "${f##*.}", "${f#*.}"][k]
    code = f"f={f}\necho {e}"
    muts = [f"f={f}\necho {x}" for x in ["${f%.*}", "${f%%.*}", "${f##*.}", "${f#*.}"] if x != e]
    return out(code, muts, why="% sondan ən qısa, %% ən uzun uyğunluğu; # əvvəldən ən qısa, ## ən uzun uyğunluğu silir.")


def m_loop(r):
    a, b = r.randint(1, 4), r.randint(5, 9)
    code = f"s=0\nfor i in $(seq {a} {b}); do\n    if (( i % 2 == 0 )); then\n        s=$(( s + i ))\n    fi\ndone\necho $s"
    return out(code)


def m_tr(r):
    w = r.choice(["salam dunya", "linux bash", "shell skript", "terminal emri"])
    k = r.randint(0, 2)
    code = f"echo '{w}' | " + ["tr 'a-z' 'A-Z'", "tr -d 'a'", "tr -s ' ' | wc -w"][k]
    return out(code)


def m_test(r):
    k = r.randint(0, 2)
    code = ["touch a.txt\nmkdir b\n[ -f a.txt ] && echo -n 1 || echo -n 0\n[ -d b ] && echo 1 || echo 0", f"x={r.randint(1, 20)}\nif [ $x -gt 10 ]; then echo boyuk; elif [ $x -eq 10 ]; then echo beraber; else echo kicik; fi",
            "s=''\n[ -z \"$s\" ] && echo bos || echo dolu"][k]
    return out(code)


def mf_cmd(r):
    xs = r.sample(FRUITS, 6)
    code = f"{mkfile('f.txt', xs)}\n___ -n 2 f.txt | head -n 1"
    return fill(code, ["head", "tail", "sort -r f.txt | head", "cat", "sort f.txt | tail"])


# ======================= İRƏLİ =======================
def a_umask(r):
    m = r.choice(["022", "027", "077", "002", "026"])
    k = r.randint(0, 1)
    code = f"umask {m}\n" + ["touch f.txt\nstat -c %a f.txt", "mkdir d\nstat -c %a d"][k]
    return out(code, why="Yeni fayl üçün baza 666, qovluq üçün 777-dir; umask-dakı bitlər bu icazələrdən çıxarılır.")


def a_links(r):
    n = r.randint(1, 3)
    code = "echo data > orijinal.txt\n" + "".join(f"ln orijinal.txt hard{i}.txt\n" for i in range(n)) + "ln -s orijinal.txt simvol.txt\nrm orijinal.txt\n"
    k = r.randint(0, 1)
    code += ["stat -c %h hard0.txt", "cat simvol.txt 2>/dev/null || echo qırıq"][k]
    return out(code, why="Sərt keçid (hard link) eyni inode-a işarə edir və orijinal silinsə də məlumat qalır; simvolik keçid isə ad vasitəsilə işarə edir.")


def a_exit(r):
    k = r.randint(0, 2)
    code = ["false; echo $?", "ls yoxdur.txt 2>/dev/null; echo $?", "( exit 3 ); echo $?"][k]
    if k == 0:
        code = "grep -q zzz /dev/null; echo $?"
    return out(code, why="$? son əmrin çıxış kodudur: 0 — uğur, sıfırdan fərqli — xəta.")


def a_sed_range(r):
    xs = r.sample(FRUITS, 7)
    a = r.randint(1, 3)
    b = a + r.randint(1, 3)
    k = r.randint(0, 1)
    code = f"{mkfile('f.txt', xs)}\n" + [f"sed -n '{a},{b}p' f.txt | tail -n 1", f"sed '{a},{b}d' f.txt | wc -l"][k]
    return out(code)


def a_xargs(r):
    n = r.randint(2, 5)
    m = r.randint(1, 3)
    code = "".join(f"echo {'x ' * (i + 1)}> f{i}.log\n" for i in range(n)) + f"echo y > notes.txt\nls *.log | xargs wc -w | tail -n 1 | awk '{{print $1}}'"
    return out(code, why="xargs siyahını əmrin arqumentlərinə çevirir; wc bir neçə fayl üçün sonda «total» sətrini verir.")


def a_array(r):
    xs = r.sample(FRUITS, 5)
    k = r.randint(0, 2)
    code = f"a=({' '.join(xs)})\n" + ["echo ${#a[@]} ${a[2]}", "a+=(yeni)\necho ${a[-1]} ${#a[@]}", "echo ${a[@]:1:2}"][k]
    return out(code)


def a_awk_group(r):
    rows = [f"{r.choice(CITIES[:3])} {r.randint(10, 50)}" for _ in range(6)]
    code = f"{mkfile('d.txt', [chr(39) + x + chr(39) for x in rows])}\nawk '{{s[$1] += $2}} END {{for (k in s) print s[k], k}}' d.txt | sort -rn | head -n 1"
    return out(code)


def a_find(r):
    n1, n2, n3 = r.randint(1, 3), r.randint(1, 3), r.randint(1, 3)
    code = (f"mkdir -p a/b/c\n" + "".join(f"touch a/x{i}.log\n" for i in range(n1)) + "".join(f"touch a/b/y{i}.log\n" for i in range(n2)) +
            "".join(f"touch a/b/c/z{i}.txt\n" for i in range(n3)))
    k = r.randint(0, 2)
    code += ["find a -name '*.log' | wc -l", "find a -maxdepth 2 -type f | wc -l", "find a -type d | wc -l"][k]
    return out(code)


def a_redirect(r):
    k = r.randint(0, 1)
    code = ["{ echo bir; echo iki >&2; echo uc; } 2>/dev/null | wc -l", "ls movcud_deyil 2>&1 >/dev/null | wc -l"][k]
    return out(code, why="2> stderr-i, > stdout-u yönləndirir; yönləndirmələrin sırası vacibdir.")


def af_param(r):
    f = r.choice(["arxiv.tar.gz", "hesabat.final.pdf", "kod.min.js"])
    code = f"f={f}\necho ___"
    return fill(code, ["${f%.*}", "${f%%.*}", "${f##*.}", "${f#*.}", "${#f}"])


BEGIN_C = [("wc", b_wc), ("ht", b_headtail), ("sort", b_sort), ("ar", b_arith), ("files", b_files), ("app", b_echo_append), ("chmod", b_chmod), ("vars", b_vars), ("fflag", bf_flag)]
BEGIN_O = [("wc", b_wc), ("ar", b_arith), ("files", b_files), ("app", b_echo_append), ("chmod", b_chmod), ("ht", b_headtail)]
MID_C = [("uniq", m_uniq), ("cut", m_cut), ("grep", m_grep), ("sed", m_sed), ("awk", m_awk), ("param", m_param), ("loop", m_loop), ("tr", m_tr), ("test", m_test), ("fcmd", mf_cmd)]
MID_O = [("uniq", m_uniq), ("cut", m_cut), ("grep", m_grep), ("awk", m_awk), ("loop", m_loop), ("tr", m_tr)]
ADV_C = [("umask", a_umask), ("links", a_links), ("exit", a_exit), ("sedr", a_sed_range), ("xargs", a_xargs), ("arr", a_array), ("ag", a_awk_group),
         ("find", a_find), ("redir", a_redirect), ("fparam", af_param)]
ADV_O = [("umask", a_umask), ("links", a_links), ("sedr", a_sed_range), ("xargs", a_xargs), ("arr", a_array), ("ag", a_awk_group), ("find", a_find), ("awk", m_awk)]

K_BEGIN = mcqs([
    ("Cari qovluğun tam yolunu göstərən əmr hansıdır?", "pwd", ["cd", "ls", "path", "whereami"]),
    ("Qovluğun məzmununu göstərən əmr hansıdır?", "ls", ["dir-list", "show", "cat", "pwd"]),
    ("Yeni qovluq yaradan əmr hansıdır?", "mkdir", ["touch", "newdir", "md-create", "mk"]),
    ("Faylı silən əmr hansıdır?", "rm", ["del", "erase", "rmdir", "unlink-all"]),
    ("Faylın məzmununu ekrana çıxaran əmr hansıdır?", "cat", ["type", "show", "print", "echo"]),
    ("Əmr haqqında kömək (təlimat) səhifəsini açan əmr hansıdır?", "man", ["help-me", "info-all", "doc", "guide"]),
    ("Faylı köçürən (kopyalayan) əmr hansıdır?", "cp", ["mv", "copy", "dup", "clone"]),
    ("Faylın adını dəyişən və ya yerini dəyişdirən əmr hansıdır?", "mv", ["cp", "rename-all", "move-file", "ren"]),
    ("Ev (home) qovluğunu ifadə edən simvol hansıdır?", "~", ["/", ".", "..", "$"]),
    ("Bir əmrin çıxışını digərinin girişinə ötürən simvol hansıdır?", "|", [">", "&", ";", "<<"]),
])
K_MID = mcqs([
    ("Sistem konfiqurasiya faylları adətən hansı qovluqda olur?", "/etc", ["/bin", "/home", "/tmp", "/usr/share/doc"]),
    ("Jurnal (log) faylları adətən hansı qovluqda saxlanılır?", "/var/log", ["/etc/log", "/tmp/log", "/home/log", "/usr/log"]),
    ("İşləyən prosesləri göstərən əmr hansıdır?", "ps", ["jobs-all", "proc", "tasklist", "run"]),
    ("Prosesi ID-sinə görə dayandırmaq üçün siqnal göndərən əmr hansıdır?", "kill", ["stop", "end", "halt", "term"]),
    ("Disk istifadəsini fayl sistemlərinə görə göstərən əmr hansıdır?", "df -h", ["du -s", "free -m", "lsblk -f", "mount -l"]),
    ("Faylın sahibini dəyişən əmr hansıdır?", "chown", ["chmod", "chgrp-only", "owner", "usermod"]),
    ("sudo əmri nə edir?", "əmri başqa istifadəçinin (adətən root) hüquqları ilə icra edir", ["istifadəçini silir", "faylı şifrələyir", "sistemi yenidən başladır", "paketi silir"]),
    ("Ubuntu/Debian-da paket quraşdırmaq üçün hansı əmr istifadə olunur?", "apt install", ["yum get", "pacman -I", "brew add", "pkg-get"]),
    ("Xidmətin (service) vəziyyətini göstərən systemd əmri hansıdır?", "systemctl status ad", ["service-list ad", "systemd show-all", "initctl ad", "ps service ad"]),
    ("chmod +x skript.sh nə edir?", "fayla icra (execute) hüququ əlavə edir", ["faylı silir", "faylı gizlədir", "faylın sahibini dəyişir", "faylı arxivləyir"]),
])
K_ADV = mcqs([
    ("SIGKILL (kill -9) ilə SIGTERM (kill -15) arasındakı fərq nədir?", "SIGTERM prosesə düzgün bağlanmaq imkanı verir, SIGKILL isə tutula bilməz və dərhal dayandırır", ["fərq yoxdur", "SIGKILL prosesi yenidən başladır", "SIGTERM tutula bilməz", "SIGKILL yalnız root üçündür"]),
    ("cron-da `0 3 * * 1` ifadəsi nə vaxt işləyir?", "hər bazar ertəsi saat 03:00-da", ["hər gün saat 03:00-da", "hər ayın 3-də", "hər saatın 3-cü dəqiqəsində", "hər bazar günü 01:03-də"]),
    ("Inode nədir?", "fayl haqqında metadata (icazələr, sahib, blok ünvanları) saxlayan struktur", ["faylın adı", "qovluğun ölçüsü", "prosesin ID-si", "diskin bölməsi"]),
    ("SUID biti qoyulmuş icra faylı necə işləyir?", "faylın sahibinin hüquqları ilə icra olunur", ["yalnız root icra edə bilər", "heç kim icra edə bilməz", "qovluqdakı faylları gizlədir", "faylı silinməz edir"]),
    ("/proc qovluğu nədir?", "nüvə (kernel) və proseslər haqqında məlumat verən virtual fayl sistemi", ["proqramların quraşdırıldığı qovluq", "müvəqqəti fayllar qovluğu", "istifadəçilərin ev qovluğu", "jurnal faylları qovluğu"]),
    ("nohup əmr & nə edir?", "əmri arxa planda, terminal bağlansa da işləməyə davam edəcək şəkildə başladır", ["əmri dayandırır", "əmri root kimi icra edir", "əmrin çıxışını silir", "əmri cron-a əlavə edir"]),
    ("Sticky bit (məs. /tmp-də) nəyi təmin edir?", "qovluqdakı faylı yalnız onun sahibi (və root) silə bilər", ["qovluğu silinməz edir", "faylları şifrələyir", "faylları avtomatik silir", "qovluğu gizlədir"]),
    ("Load average (uptime-da) nəyi göstərir?", "müəyyən dövr ərzində icra üçün gözləyən və ya işləyən proseslərin orta sayını", ["CPU temperaturunu", "yaddaş istifadəsini faizlə", "disk sürətini", "şəbəkə trafikini"]),
])
BEGIN_C += K_BEGIN
MID_C += K_MID
ADV_C += K_ADV
LEVELS = {"beginner": (BEGIN_C, BEGIN_O), "intermediate": (MID_C, MID_O), "advanced": (ADV_C, ADV_O)}
