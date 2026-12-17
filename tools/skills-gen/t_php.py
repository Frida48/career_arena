"""PHP: kod şablonları (php CLI ilə real icra) və bilik sualları."""
from skcore import Bad, mcqs

L = "php"
WORDS = ["php", "kitab", "dunya", "proqram", "alma", "server", "telefon", "baki", "masa", "qelem"]


def prog(body):
    return "<?php\n" + body.strip("\n") + "\n"


def out(code, muts=(), extra=(), why="", ask=None):
    d = dict(kind="out", lang=L, code=code, muts=list(muts), extra=list(extra), why=why)
    if ask:
        d["ask"] = ask
    return d


def fill(code, cands, space=(), why="", ask=None):
    d = dict(kind="fill", lang=L, code=code, cands=list(cands), space=list(space), why=why)
    if ask:
        d["ask"] = ask
    return d


# ======================= BAŞLANĞIC =======================
def b_arith(r):
    a, b, c = r.randint(7, 40), r.choice([2, 4, 5]), r.randint(1, 9)
    op = r.choice(["%", "*", "-", "intdiv"])
    e = f"intdiv($a, $b) + {c}" if op == "intdiv" else f"$a {op} $b + {c}"
    code = prog(f"$a = {a};\n$b = {b};\necho {e};")
    muts = [prog(f"echo {a} {o} {b} + {c};") for o in ["%", "*", "-", "/"]] + [prog(f"echo intdiv({a}, {b}) + {c};")]
    return out(code, [m for m in muts if m != code])


def b_div(r):
    a, b = r.randint(7, 30), r.choice([2, 4, 5, 8, 3])
    code = prog(f'echo {a} / {b}, " ", intdiv({a}, {b}), " ", {a} % {b};')
    return out(code, why="PHP-də / bölmə qalıqlı olduqda float, tam bölünəndə int qaytarır; intdiv tam bölmədir.")


def b_concat(r):
    a, b = r.randint(1, 9), r.randint(1, 9)
    k = r.randint(0, 3)
    e = [f'"{a}" + "{b}"', f'"{a}" . "{b}"', f'{a} . {b}', f'"{a}" . {b} + 1'][k]
    if k == 3:
        raise Bad  # PHP 8-də prioritet dəyişib; qarışıq ifadədən qaçırıq
    return out(prog(f"echo {e};"), extra=[str(a + b), f"{a}{b}", f"{a} {b}", f"{a}.{b}", f"{a}+{b}"],
               why="«.» sətir birləşdirmə, «+» isə ədədi toplama operatorudur (rəqəmli sətirlər ədədə çevrilir).")


def b_string(r):
    w = r.choice(WORDS)
    k = r.randint(0, 2)
    i = r.randrange(len(w) - 1)
    n = r.randint(2, len(w) - i)
    if k == 0:
        code = prog(f'$s = "{w}";\necho substr($s, {i}, {n}), " ", strlen($s);')
        muts = [prog(f'echo substr("{w}", {i}, {n + 1}), " ", {len(w)};'), prog(f'echo substr("{w}", {i + 1}, {n}), " ", {len(w)};')]
    elif k == 1:
        code = prog(f'$s = "{w}";\necho strtoupper($s[{i}]), strrev($s);')
        muts = []
    else:
        code = prog(f'$s = "{w}";\necho strpos($s, "{w[i]}"), " ", ucfirst($s);')
        muts = []
    return out(code, muts, why="substr($s, start, length) — start mövqeyindən length sayda simvol.")


def b_loop(r):
    a, b, st = r.randint(0, 3), r.randint(6, 12), r.choice([1, 2, 3])
    code = prog(f"$t = 0;\nfor ($i = {a}; $i < {b}; $i += {st}) {{\n    $t += $i;\n}}\necho $t;")
    muts = [prog(f"$t = 0;\nfor ($i = {a}; $i <= {b}; $i += {st}) $t += $i;\necho $t;"), prog(f"$t = 0;\nfor ($i = {a + 1}; $i < {b}; $i += {st}) $t += $i;\necho $t;")]
    return out(code, muts)


def b_if(r):
    x = r.randint(-5, 25)
    a, b = sorted(r.sample(range(0, 20), 2))
    code = prog(f'$x = {x};\nif ($x > {b}) {{\n    echo "A";\n}} elseif ($x > {a}) {{\n    echo "B";\n}} elseif ($x == {a}) {{\n    echo "C";\n}} else {{\n    echo "D";\n}}')
    return out(code, extra=["A", "B", "C", "D", "AB"])


def b_array(r):
    xs = r.sample(range(1, 30), 5)
    v = r.randint(30, 60)
    k = r.randint(0, 1)
    lst = ", ".join(map(str, xs))
    if k == 0:
        code = prog(f"$a = [{lst}];\n$a[] = {v};\narray_shift($a);\necho count($a), \" \", $a[0];")
    else:
        code = prog(f"$a = [{lst}];\necho array_sum($a), \" \", max($a) - min($a);")
    return out(code)


def b_loose(r):
    pairs = [('0 == "a"', '0 === "a"'), ('"1" == "01"', '"1" === "01"'), ('100 == "1e2"', '100 === "1e2"'), ('null == false', 'null === false'), ('"abc" == 0', '"abc" === 0')]
    a, b = r.choice(pairs)
    code = prog(f"var_dump({a});\nvar_dump({b});")
    run = prog(f'echo ({a}) ? "true" : "false", " ", ({b}) ? "true" : "false";')
    d = dict(kind="out", lang=L, code=run, muts=[], extra=["true true", "false false", "true false", "false true"],
             why="== tipləri çevirərək, === isə tip və dəyəri birlikdə müqayisə edir (PHP 8 qaydaları ilə).")
    return d


def bf_op(r):
    a, b = r.randint(10, 30), r.randint(3, 7)
    ops = ["+", "-", "*", "%", "."]
    op = r.choice(ops)
    return fill(prog(f"$a = {a};\n$b = {b};\necho $a ___ $b;"), [op] + [o for o in ops if o != op])


def bo_num(r):
    a, b, c = r.randint(2, 9), r.randint(2, 9), r.randint(2, 5)
    return out(prog(f"$x = {a};\n$x += {b};\n$x *= {c};\n$x %= 7;\necho $x;"))


def bo_while(r):
    n = r.randint(20, 90)
    d = r.choice([2, 3])
    return out(prog(f"$n = {n};\n$k = 0;\nwhile ($n > 0) {{\n    $n = intdiv($n, {d});\n    $k++;\n}}\necho $k;"))


# ======================= ORTA =======================
def m_assoc(r):
    names = r.sample(["Ali", "Leyla", "Murad", "Aysel", "Kamran"], 3)
    vals = r.sample(range(50, 100), 3)
    arr = ", ".join(f'"{n}" => {v}' for n, v in zip(names, vals))
    k = r.randint(0, 1)
    if k == 0:
        code = prog(f"$b = [{arr}];\narsort($b);\necho array_key_first($b), \" \", array_sum($b);")
    else:
        code = prog(f"$b = [{arr}];\n$b[\"{names[0]}\"] += 10;\nunset($b[\"{names[1]}\"]);\necho count($b), \" \", implode(\",\", array_keys($b));")
    return out(code)


def m_func(r):
    a, b = r.randint(2, 9), r.randint(2, 6)
    code = prog(f"function f($x, $y = {b}, $z = 1) {{\n    return $x * $y + $z;\n}}\necho f({a}), \" \", f({a}, z: {b}), \" \", f({a}, {a});")
    return out(code, why="Adlı arqumentlər (z: ...) PHP 8-dən dəstəklənir.")


def m_array_fn(r):
    xs = r.sample(range(1, 15), 6)
    m = r.choice([2, 3])
    code = prog(f"$a = [{', '.join(map(str, xs))}];\n$r = array_map(fn($x) => $x * $x, array_filter($a, fn($x) => $x % {m} == 0));\necho implode(\",\", $r);")
    return out(code)


def m_ref(r):
    a, b = r.randint(1, 9), r.randint(1, 9)
    code = prog(f"function f($x, &$y) {{\n    $x += 10;\n    $y += 10;\n}}\n$a = {a};\n$b = {b};\nf($a, $b);\necho $a, \" \", $b;")
    return out(code, extra=[f"{a + 10} {b + 10}", f"{a} {b}", f"{a + 10} {b}"], why="& ilə ötürülən parametr çağıranın dəyişəninə istinad edir.")


def m_str_fn(r):
    s = r.choice(["a-b-c-d", "10,20,30", "bir iki uc", "x::y::z"])
    sep = {"a-b-c-d": "-", "10,20,30": ",", "bir iki uc": " ", "x::y::z": "::"}[s]
    code = prog(f'$p = explode("{sep}", "{s}");\necho count($p), " ", implode("+", array_reverse($p));')
    return out(code)


def m_class(r):
    a, b = r.randint(1, 9), r.randint(1, 9)
    code = prog(f"class Counter {{\n    private int $n;\n    public function __construct(int $s) {{ $this->n = $s; }}\n    public function add(int $k): static {{ $this->n += $k; return $this; }}\n"
                f"    public function get(): int {{ return $this->n; }}\n}}\n$c = new Counter({a});\n$d = $c;\n$c->add({b})->add(1);\necho $c->get(), \" \", $d->get();")
    return out(code, extra=[f"{a + b + 1} {a}", f"{a + b} {a + b}", f"{a + 1} {a + 1}"], why="Obyektlər istinadla mənimsədilir: $d və $c eyni obyektdir.")


def m_match(r):
    v = r.randint(0, 12)
    code = prog(f'$v = {v};\necho match(true) {{\n    $v === 0 => "sıfır",\n    $v < 4 => "kiçik",\n    $v < 10 => "orta",\n    default => "böyük",\n}};')
    return out(code, extra=["sıfır", "kiçik", "orta", "böyük"])


def m_null(r):
    a = r.randint(1, 9)
    code = prog(f'$u = ["ad" => "Ali", "yas" => null];\necho $u["yas"] ?? {a}, " ", $u["seher"] ?? "yox", " ", isset($u["yas"]) ? 1 : 0;')
    return out(code, why="?? sol tərəf mövcud deyilsə və ya null-dırsa sağ tərəfi qaytarır; isset null üçün false verir.")


def mf_fn(r):
    xs = r.sample(range(1, 20), 5)
    fns = ["array_sum", "max", "min", "count", "array_product"]
    f = r.choice(fns[:4])
    return fill(prog(f"$a = [{', '.join(map(str, xs))}];\necho ___($a);"), [f] + [x for x in fns if x != f])


def mo_assoc(r):
    xs = r.sample(range(1, 9), 4)
    return out(prog(f"$a = [{', '.join(map(str, xs))}];\n$s = 0;\nforeach ($a as $i => $v) {{\n    $s += $i * $v;\n}}\necho $s;"))


# ======================= İRƏLİ =======================
def a_static(r):
    a = r.randint(1, 5)
    code = prog(f"class C {{\n    public static int $count = 0;\n    public int $id;\n    public function __construct() {{\n        self::$count++;\n        $this->id = self::$count * {a};\n    }}\n}}\n$x = new C();\n$y = new C();\necho $x->id, \" \", $y->id, \" \", C::$count;")
    return out(code)


def a_inherit(r):
    a, b = r.randint(1, 9), r.randint(1, 9)
    code = prog(f"class A {{\n    protected int $v = {a};\n    public function get(): int {{ return $this->v; }}\n    public static function make(): static {{ return new static(); }}\n}}\n"
                f"class B extends A {{\n    protected int $v = {a + b};\n    public function get(): int {{ return parent::get() * 2; }}\n}}\n$x = B::make();\necho $x->get(), \" \", get_class($x);")
    return out(code, why="new static() çağırışın edildiyi sinfi (late static binding) yaradır.")


def a_closure(r):
    a, k = r.randint(0, 5), r.randint(2, 4)
    code = prog(f"function counter($c) {{\n    return function () use (&$c) {{\n        $c += {k};\n        return $c;\n    }};\n}}\n$f = counter({a});\n$g = counter({a});\n$f();\n$f();\necho $f(), \" \", $g();")
    return out(code, why="use (&$c) dəyişəni istinadla tutur.")


def a_closure_val(r):
    a = r.randint(1, 9)
    code = prog(f"$x = {a};\n$f = function () use ($x) {{ return $x * 2; }};\n$g = fn() => $x * 3;\n$x = 100;\necho $f(), \" \", $g();")
    return out(code, extra=[f"200 300", f"{a * 2} 300", f"200 {a * 3}"], why="use ($x) və ox funksiyası dəyəri yaradılma anında surətləyir.")


def a_generator(r):
    n = r.randint(4, 7)
    code = prog(f"function gen($n) {{\n    for ($i = 0; $i < $n; $i++) {{\n        if ($i % 2) yield $i => $i * $i;\n    }}\n}}\n$s = 0;\nforeach (gen({n}) as $k => $v) {{\n    $s += $k + $v;\n}}\necho $s;")
    return out(code)


def a_exception(r):
    a = r.choice([0, 2])
    code = prog(f'function f($x) {{\n    try {{\n        return intdiv(10, $x);\n    }} catch (DivisionByZeroError $e) {{\n        return -1;\n    }} finally {{\n        echo "F ";\n    }}\n}}\necho f({a}) + f(5);')
    return out(code, why="finally bloku return-dən əvvəl icra olunur.")


def a_spread(r):
    a = r.sample(range(1, 9), 3)
    b = r.sample(range(1, 9), 2)
    code = prog(f"function s(...$n) {{ return array_sum($n) * count($n); }}\n$a = [{', '.join(map(str, a))}];\necho s(...$a, ...[{', '.join(map(str, b))}]);")
    return out(code)


def a_sort(r):
    names = r.sample(["Ali", "Leyla", "Murad", "Aysel", "Kamran", "Nigar"], 4)
    ages = [r.randint(18, 30) for _ in range(4)]
    arr = ", ".join(f'["n" => "{n}", "a" => {a}]' for n, a in zip(names, ages))
    code = prog(f"$p = [{arr}];\nusort($p, fn($x, $y) => $y[\"a\"] <=> $x[\"a\"] ?: strcmp($x[\"n\"], $y[\"n\"]));\necho $p[0][\"n\"], \" \", $p[3][\"a\"];")
    return out(code, why="<=> (spaceship) operatoru -1, 0 və ya 1 qaytarır.")


def a_recursion(r):
    n = r.randint(1000, 99999)
    return out(prog(f"function f($n) {{\n    return $n == 0 ? 0 : $n % 10 + f(intdiv($n, 10));\n}}\necho f({n});"))


def af_num(r):
    t = r.randint(2, 6)
    code = prog("function f($n) {\n    return $n <= 1 ? 1 : $n * f($n - 1);\n}\necho f(___) % 7;")
    return fill(code, [str(t)] + [str(x) for x in range(0, 9) if x != t][:4], space=[str(x) for x in range(0, 12) if x != t],
                ask="Proqramın çıxışı «{out}» olması üçün ___ yerinə hansı tam ədəd yazılmalıdır?")


BEGIN_C = [("arith", b_arith), ("div", b_div), ("concat", b_concat), ("str", b_string), ("loop", b_loop), ("if", b_if), ("arr", b_array),
           ("loose", b_loose), ("fop", bf_op)]
BEGIN_O = [("arith", b_arith), ("loop", b_loop), ("num", bo_num), ("while", bo_while), ("arr", b_array), ("div", b_div)]
MID_C = [("assoc", m_assoc), ("func", m_func), ("afn", m_array_fn), ("ref", m_ref), ("sfn", m_str_fn), ("cls", m_class), ("match", m_match),
         ("null", m_null), ("fm", mf_fn)]
MID_O = [("assoc", m_assoc), ("func", m_func), ("sfn", m_str_fn), ("cls", m_class), ("fe", mo_assoc), ("afn", m_array_fn)]
ADV_C = [("static", a_static), ("inh", a_inherit), ("clo", a_closure), ("clov", a_closure_val), ("gen", a_generator), ("exc", a_exception),
         ("spread", a_spread), ("sort", a_sort), ("fnum", af_num)]
ADV_O = [("static", a_static), ("inh", a_inherit), ("clo", a_closure), ("gen", a_generator), ("spread", a_spread), ("rec", a_recursion), ("fnum", af_num)]

K_BEGIN = mcqs([
    ("PHP kodu hansı teqlə başlayır?", "<?php", ["<php>", "<?", "<script php>", "#php"]),
    ("PHP-də dəyişən adı hansı simvolla başlayır?", "$", ["@", "#", "&", "%"]),
    ("Ekrana mətn çıxarmaq üçün ən çox istifadə olunan konstruksiya hansıdır?", "echo", ["print_line", "console.log", "write", "printf_ln"]),
    ("PHP-də sətirləri birləşdirmək üçün hansı operator istifadə olunur?", ".", ["+", "&", ",", "++"]),
    ("Massivin elementlərinin sayını hansı funksiya qaytarır?", "count()", ["length()", "size()", "len()", "total()"]),
    ("Formdan POST metodu ilə göndərilən məlumat hansı massivdə olur?", "$_POST", ["$_GET", "$POST", "$_REQUEST_POST", "$_FORM"]),
    ("Sətrin uzunluğunu hansı funksiya qaytarır?", "strlen()", ["count()", "length()", "str_size()", "len()"]),
    ("PHP-də sabit necə təyin olunur?", "define(\"AD\", 5); və ya const AD = 5;", ["let AD = 5;", "$AD = const 5;", "final AD = 5;", "constant AD 5;"]),
    ("Tək sətirlik şərh necə yazılır?", "// şərh və ya # şərh", ["<!-- şərh -->", "-- şərh", "; şərh", "' şərh"]),
    ("Başqa PHP faylını qoşub, tapılmadıqda fatal xəta verən əmr hansıdır?", "require", ["include", "import", "use", "load"]),
])
K_MID = mcqs([
    ("include ilə require arasındakı fərq nədir?", "fayl tapılmadıqda include xəbərdarlıq verib davam edir, require isə dayanır", ["fərq yoxdur", "require xəbərdarlıq verir", "include faylı iki dəfə qoşur", "require yalnız sinifləri qoşur"]),
    ("Sessiya dəyişənlərindən istifadə etməzdən əvvəl hansı funksiya çağırılmalıdır?", "session_start()", ["session_begin()", "start_session()", "session_open()", "session_init()"]),
    ("Massivin sonuna element əlavə edən funksiya hansıdır?", "array_push()", ["array_add()", "array_append()", "push()", "array_insert()"]),
    ("isset() funksiyası nə yoxlayır?", "dəyişənin mövcud olduğunu və null olmadığını", ["dəyişənin boş sətir olduğunu", "dəyişənin ədəd olduğunu", "dəyişənin massiv olduğunu", "dəyişənin sabit olduğunu"]),
    ("Sinfin xüsusiyyətinə obyekt daxilindən necə müraciət olunur?", "$this->ad", ["this.ad", "self->ad", "$self.ad", "@ad"]),
    ("Interfeysi reallaşdırmaq üçün hansı açar söz istifadə olunur?", "implements", ["extends", "uses", "inherits", "interface"]),
    ("trait nə üçündür?", "metodları bir neçə sinifdə təkrar istifadə etmək üçün", ["sinfi abstrakt etmək üçün", "sabit təyin etmək üçün", "istisna yaratmaq üçün", "fayl qoşmaq üçün"]),
    ("PDO nədir?", "verilənlər bazasına müraciət üçün vahid interfeys", ["şablon mühərriki", "sessiya meneceri", "paket meneceri", "test kitabxanası"]),
])
K_ADV = mcqs([
    ("SQL injection-dan qorunmaq üçün PDO-da nə istifadə olunmalıdır?", "hazır (prepared) sorğular və parametr bağlama", ["addslashes() həmişə kifayətdir", "sorğunu böyük hərflə yazmaq", "mysql_query()", "eval()"]),
    ("Composer nədir?", "PHP üçün asılılıq meneceri", ["veb server", "kod redaktoru", "verilənlər bazası", "keş sistemi"]),
    ("PSR-4 standartı nəyi müəyyən edir?", "ad fəzaları ilə fayl yollarının avtomatik yüklənmə (autoload) qaydasını", ["kod üslubunu", "HTTP mesajlarını", "loqlama interfeysini", "keş interfeysini"]),
    ("readonly xassə (PHP 8.1) haqqında hansı doğrudur?", "yalnız bir dəfə, sinif daxilində başlanğıc dəyər ala bilər", ["heç vaxt dəyər ala bilməz", "istənilən yerdən dəyişdirilə bilər", "yalnız statik ola bilər", "yalnız massiv ola bilər"]),
    ("password_hash() funksiyası nə üçün istifadə olunur?", "parolları təhlükəsiz (duzlu hash ilə) saxlamaq üçün", ["parolu şifrələyib geri açmaq üçün", "parolu e-poçtla göndərmək üçün", "parolun uzunluğunu yoxlamaq üçün", "təsadüfi parol yaratmaq üçün"]),
    ("htmlspecialchars() funksiyasının əsas məqsədi nədir?", "çıxışda XSS-in qarşısını almaq üçün xüsusi HTML simvollarını entity-lərə çevirmək", ["HTML-i silmək", "SQL injection-u dayandırmaq", "sətri şifrələmək", "faylı yükləmək"]),
    ("enum (PHP 8.1) haqqında hansı doğrudur?", "sabit hallar dəstini təyin edir və backed enum dəyərə malik ola bilər", ["massivin növüdür", "yalnız ədədləri saxlayır", "interfeysi əvəz edir", "sinifdən miras alır"]),
    ("OPcache nə edir?", "kompilyasiya olunmuş bayt-kodu yaddaşda saxlayaraq performansı artırır", ["verilənlər bazasını keşləyir", "sessiyaları saxlayır", "şəkilləri sıxır", "xətaları loqlayır"]),
])
BEGIN_C += K_BEGIN
MID_C += K_MID
ADV_C += K_ADV
LEVELS = {"beginner": (BEGIN_C, BEGIN_O), "intermediate": (MID_C, MID_O), "advanced": (ADV_C, ADV_O)}
