"""Go: kod şablonları (go build ilə real icra) və bilik sualları.
Qeyri-deterministik konstruksiyalardan (map-in dövrlə gəzilməsi, goroutine sırası) qaçılır."""
from skcore import Bad, mcqs

L = "go"
WORDS = ["golang", "kitab", "dunya", "proqram", "alma", "server", "telefon", "baki", "masa", "qelem"]


def prog(body, pre="", imports=("fmt",)):
    body = "\n".join("\t" + l if l else "" for l in body.strip("\n").split("\n"))
    imp = f'import "{imports[0]}"' if len(imports) == 1 else "import (\n" + "".join(f'\t"{i}"\n' for i in imports) + ")"
    return f"package main\n\n{imp}\n\n" + (pre.strip("\n") + "\n\n" if pre else "") + f"func main() {{\n{body}\n}}"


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


P = "fmt.Println"


# ======================= BAŞLANĞIC =======================
def b_arith(r):
    a, b, c = r.randint(7, 40), r.randint(2, 9), r.randint(1, 9)
    op = r.choice(["/", "%", "*"])
    code = prog(f"a, b := {a}, {b}\n{P}(a{op}b + {c})")
    muts = [prog(f"{P}({a}{o}{b} + {c})") for o in ["/", "%", "*", "-"] if o != op] + [prog(f"{P}({a}{op}({b} + {c}))")]
    return out(code, muts, why="İki tam ədədin bölünməsi tam ədəd verir.")


def b_float(r):
    a, b = r.randint(7, 30), r.choice([2, 4, 5, 8])
    code = prog(f"x := {a} / {b}\ny := float64({a}) / {b}\n{P}(x, y)")
    muts = [prog(f"{P}({a // b}, {a // b})"), prog(f"{P}({a / b}, {a / b})"), prog(f"{P}({a // b + 1}, {a / b})")]
    return out(code, muts, why="Tam ədəd sabitləri arasında / tam bölmədir; float64-ə çevirəndə həqiqi bölmə alınır.")


def b_string(r):
    w = r.choice(WORDS)
    i, j = sorted(r.sample(range(len(w) + 1), 2))
    if j - i < 2:
        raise Bad
    k = r.randint(0, 1)
    if k == 0:
        code = prog(f's := "{w}"\n{P}(s[{i}:{j}], len(s))')
        muts = [prog(f'{P}("{w}"[{i}:{min(j + 1, len(w))}], {len(w)})'), prog(f'{P}("{w}"[{i + 1}:{j}], {len(w)})'), prog(f'{P}("{w}"[{i}:{j}], {len(w) - 1})')]
    else:
        code = prog(f's := "{w}"\n{P}(string(s[{i}]), s[{i}])')
        muts = [prog(f'{P}(string("{w}"[{i + 1 if i + 1 < len(w) else 0}]), "{w}"[{i}])')]
    return out(code, muts, why="s[i:j] i-ci baytdan j-ci bayta qədər (j daxil deyil); s[i] bayt (ədəd) qaytarır.")


def b_loop(r):
    a, b, st = r.randint(0, 3), r.randint(6, 12), r.choice([1, 2, 3])
    code = prog(f"t := 0\nfor i := {a}; i < {b}; i += {st} {{\n\tt += i\n}}\n{P}(t)")
    muts = [prog(f"t := 0\nfor i := {a}; i <= {b}; i += {st} {{\n\tt += i\n}}\n{P}(t)"), prog(f"t := 0\nfor i := {a + 1}; i < {b}; i += {st} {{\n\tt += i\n}}\n{P}(t)"),
            prog(f"t := 0\nfor i := {a}; i < {b}; i += {st} {{\n\tt++\n}}\n{P}(t)")]
    return out(code, muts)


def b_if(r):
    x = r.randint(-5, 25)
    a, b = sorted(r.sample(range(0, 20), 2))
    code = prog(f'x := {x}\nif x > {b} {{\n\t{P}("A")\n}} else if x > {a} {{\n\t{P}("B")\n}} else if x == {a} {{\n\t{P}("C")\n}} else {{\n\t{P}("D")\n}}')
    return out(code, extra=["A", "B", "C", "D", "AB", "BC"])


def b_switch(r):
    v = r.randint(1, 4)
    code = prog(f'v := {v}\ns := ""\nswitch v {{\ncase 1:\n\ts += "a"\n\tfallthrough\ncase 2:\n\ts += "b"\ncase 3:\n\ts += "c"\ndefault:\n\ts += "d"\n}}\n{P}(s)')
    return out(code, extra=["a", "b", "c", "d", "ab", "abc", "abcd", "bc", "cd"], why="Go-da case-lər avtomatik keçid etmir; yalnız fallthrough açıq yazıldıqda növbəti case-ə keçilir.")


def b_slice(r):
    xs = r.sample(range(1, 30), 5)
    v = r.randint(30, 60)
    k = r.randint(0, 1)
    lst = ", ".join(map(str, xs))
    if k == 0:
        code = prog(f"a := []int{{{lst}}}\na = append(a, {v})\n{P}(len(a), a[1:3])")
    else:
        i = r.randint(0, 2)
        code = prog(f"a := []int{{{lst}}}\nb := a[{i}:{i + 2}]\nb[0] = {v}\n{P}(a[{i}], len(b))")
    return out(code, why="Kəsik (slice) əsas massivə istinad edir: kəsikdəki dəyişiklik ilkin massivdə də görünür.")


def b_multi(r):
    a, b = r.randint(10, 50), r.randint(2, 9)
    pre = "func divmod(a, b int) (int, int) {\n\treturn a / b, a % b\n}"
    code = prog(f"q, m := divmod({a}, {b})\n{P}(q, m)", pre)
    return out(code, extra=[f"{a % b} {a // b}", f"{a / b:.1f} {a % b}"], why="Funksiya bir neçə dəyər qaytara bilər.")


def bf_op(r):
    a, b = r.randint(10, 30), r.randint(3, 7)
    ops = ["+", "-", "*", "/", "%"]
    op = r.choice(ops)
    return fill(prog(f"a, b := {a}, {b}\n{P}(a ___ b)"), [op] + [o for o in ops if o != op])


def bf_cmp(r):
    n = r.randint(4, 9)
    return fill(prog(f"c := 0\nfor i := 0; i ___ {n}; i++ {{\n\tc++\n}}\n{P}(c)"), ["<", "<=", ">", ">=", "=="])


def bo_num(r):
    a, b, c = r.randint(2, 9), r.randint(2, 9), r.randint(2, 5)
    return out(prog(f"x := {a}\nx += {b}\nx *= {c}\nx %= 7\n{P}(x)"))


def bo_while(r):
    n = r.randint(20, 90)
    d = r.choice([2, 3])
    return out(prog(f"n, k := {n}, 0\nfor n > 0 {{\n\tn /= {d}\n\tk++\n}}\n{P}(k)"), why="Go-da while yoxdur; şərtli for istifadə olunur.")


# ======================= ORTA =======================
def m_defer(r):
    n = r.randint(3, 4)
    body = "".join(f"defer fmt.Print({i}, \" \")\n" for i in range(1, n + 1)) + 'fmt.Print("start ")'
    code = prog(body)
    return out(code, why="defer ilə qeyd olunan çağırışlar funksiya bitəndə tərs sırada (LIFO) icra olunur.")


def m_map(r):
    w = r.choice(["banana", "mississippi", "abracadabra", "programming", "kakadu"])
    code = prog(f'm := map[rune]int{{}}\nfor _, ch := range "{w}" {{\n\tm[ch]++\n}}\nmx := 0\nfor _, v := range m {{\n\tif v > mx {{\n\t\tmx = v\n\t}}\n}}\n{P}(len(m), mx)')
    return out(code)


def m_map_print(r):
    keys = r.sample(["b", "a", "d", "c", "e"], 3)
    vals = r.sample(range(1, 9), 3)
    code = prog(f"m := map[string]int{{{', '.join(f'{chr(34)}{k}{chr(34)}: {v}' for k, v in zip(keys, vals))}}}\ndelete(m, \"{keys[0]}\")\nm[\"z\"] = 0\n{P}(m)")
    return out(code, why="fmt map-i açarlara görə sıralanmış şəkildə çap edir.")


def m_struct(r):
    a, b = r.randint(1, 9), r.randint(1, 9)
    pre = "type Counter struct {\n\tn int\n}\n\nfunc (c Counter) IncVal() {\n\tc.n++\n}\n\nfunc (c *Counter) IncPtr() {\n\tc.n++\n}"
    code = prog(f"c := Counter{{n: {a}}}\nc.IncVal()\nc.IncPtr()\nc.IncPtr()\nd := c\nd.IncPtr()\n{P}(c.n, d.n)", pre)
    return out(code, extra=[f"{a + 3} {a + 4}", f"{a + 2} {a + 2}", f"{a} {a + 1}", f"{a + 3} {a + 3}"],
               why="Dəyər qəbuledicisi (value receiver) surət üzərində işləyir; göstərici qəbuledicisi ilkin struktur dəyişir. d := c surətdir.")


def m_range_copy(r):
    xs = r.sample(range(1, 9), 4)
    code = prog(f"a := []int{{{', '.join(map(str, xs))}}}\nfor _, v := range a {{\n\tv *= 10\n}}\nfor i := range a {{\n\ta[i] += 1\n}}\n{P}(a)")
    return out(code, why="range dövründə v elementin surətidir; dəyişmək üçün indeks istifadə olunmalıdır.")


def m_closure(r):
    a, k = r.randint(0, 5), r.randint(2, 4)
    pre = f"func counter(start int) func() int {{\n\tc := start\n\treturn func() int {{\n\t\tc += {k}\n\t\treturn c\n\t}}\n}}"
    code = prog(f"f := counter({a})\ng := counter({a})\nf()\nf()\n{P}(f(), g())", pre)
    return out(code, why="Hər counter çağırışı öz c dəyişənini tutur.")


def m_strings(r):
    s = r.choice(["a-b-c-d", "10,20,30", "bir iki uc", "x::y::z"])
    sep = {"a-b-c-d": "-", "10,20,30": ",", "bir iki uc": " ", "x::y::z": "::"}[s]
    k = r.randint(0, 1)
    if k == 0:
        code = prog(f'p := strings.Split("{s}", "{sep}")\n{P}(len(p), strings.Join(p, "+"))', imports=("fmt", "strings"))
    else:
        code = prog(f's := "{s}"\n{P}(strings.Count(s, "{sep}"), strings.ToUpper(s[:3]), strings.Contains(s, "{s[-1]}"))', imports=("fmt", "strings"))
    return out(code)


def m_rune(r):
    w = r.choice(["Bakı", "gül", "şəhər", "Gəncə", "üzüm", "çay"])
    code = prog(f's := "{w}"\n{P}(len(s), len([]rune(s)))')
    return out(code, why="len(string) baytların sayını verir; Azərbaycan hərfləri (ə, ş, ç, ü, ı...) UTF-8-də 2 bayt tutur.")


def m_strconv(r):
    a, b = r.randint(1, 99), r.randint(1, 99)
    code = prog(f's := strconv.Itoa({a}) + strconv.Itoa({b})\nn, _ := strconv.Atoi(s)\n{P}(n + 1, len(s))', imports=("fmt", "strconv"))
    return out(code)


def m_error(r):
    a = r.choice([0, 2, 5])
    pre = 'func div(a, b int) (int, error) {\n\tif b == 0 {\n\t\treturn 0, errors.New("sıfıra bölmə")\n\t}\n\treturn a / b, nil\n}'
    code = prog(f'v, err := div(10, {a})\nif err != nil {{\n\t{P}("xəta:", err)\n\treturn\n}}\n{P}("nəticə:", v)', pre, imports=("errors", "fmt"))
    return out(code, extra=["xəta: sıfıra bölmə", "nəticə: 0", "nəticə: 5", "nəticə: 2", "xəta: <nil>"])


def mf_kw(r):
    code = prog('for i := 0; i < 3; i++ {\n\t___ fmt.Print(i)\n}\nfmt.Println()')
    return fill(code, ["defer", "go", "return", "break", "var"], ask="Proqramın çıxışı «{out}» olması üçün ___ yerinə hansı açar söz yazılmalıdır?")


def mo_slice(r):
    xs = r.sample(range(1, 9), 5)
    return out(prog(f"a := []int{{{', '.join(map(str, xs))}}}\ns := 0\nfor i, v := range a {{\n\tif i%2 == 0 {{\n\t\ts += v\n\t}}\n}}\n{P}(s)"))


# ======================= İRƏLİ =======================
def a_interface(r):
    a, b = r.randint(2, 9), r.randint(2, 9)
    pre = (f"type Shape interface {{\n\tArea() int\n}}\n\ntype Rect struct{{ w, h int }}\ntype Sq struct{{ s int }}\n\n"
           f"func (r Rect) Area() int {{ return r.w * r.h }}\nfunc (s Sq) Area() int  {{ return s.s * s.s }}")
    code = prog(f"shapes := []Shape{{Rect{{{a}, {b}}}, Sq{{{a}}}}}\nt := 0\nfor _, s := range shapes {{\n\tt += s.Area()\n}}\n{P}(t)", pre)
    return out(code, why="Go-da interfeys gizli (implicit) şəkildə reallaşdırılır: lazımi metodları olan istənilən tip uyğundur.")


def a_defer_loop(r):
    n = r.randint(3, 4)
    pre = "func f() (r int) {\n\tdefer func() { r *= 2 }()\n\treturn " + str(n) + "\n}"
    code = prog(f"{P}(f())", pre)
    return out(code, extra=[str(n), str(n + 2), str(n * 4), "0"], why="Adlandırılmış qaytarma dəyəri return-dən sonra işləyən defer tərəfindən dəyişdirilə bilər.")


def a_shadow(r):
    a, b = r.randint(1, 9), r.randint(1, 9)
    code = prog(f"x := {a}\nif true {{\n\tx := {b}\n\tx++\n}}\nif true {{\n\tx = x + {b}\n}}\n{P}(x)")
    return out(code, extra=[str(b + 1), str(a + b + 1), str(2 * b + 1), str(a)], why="Daxili blokda := yeni dəyişən yaradır və xarici x-i kölgələyir.")


def a_append_alias(r):
    xs = r.sample(range(1, 9), 3)
    code = prog(f"a := make([]int, 3, 10)\ncopy(a, []int{{{', '.join(map(str, xs))}}})\nb := append(a, 99)\nc := append(a, 77)\n{P}(b[3], c[3], len(a))")
    return out(code, extra=["99 77 3", "99 99 3", "77 77 4", "99 77 4"], why="Tutum (capacity) yetərli olduqda append eyni əsas massivi istifadə edir; b və c eyni yaddaşı paylaşır.")


def a_goroutine(r):
    n = r.randint(5, 20)
    code = prog(f"var wg sync.WaitGroup\nvar mu sync.Mutex\ntotal := 0\nfor i := 1; i <= {n}; i++ {{\n\twg.Add(1)\n\tgo func(v int) {{\n\t\tdefer wg.Done()\n\t\tmu.Lock()\n\t\ttotal += v\n\t\tmu.Unlock()\n\t}}(i)\n}}\nwg.Wait()\n{P}(total)",
                imports=("fmt", "sync"))
    return out(code, why="WaitGroup bütün goroutine-lərin bitməsini gözləyir, Mutex isə total-a eyni anda yalnız bir goroutine-in yazmasını təmin edir.")


def a_channel(r):
    xs = r.sample(range(1, 20), 4)
    code = prog(f"ch := make(chan int, {len(xs)})\nfor _, v := range []int{{{', '.join(map(str, xs))}}} {{\n\tch <- v * 2\n}}\nclose(ch)\ns := 0\nfor v := range ch {{\n\ts += v\n}}\n{P}(s, len(ch))")
    return out(code, why="Buferli kanal bağlandıqdan sonra range qalan bütün dəyərləri oxuyur.")


def a_iota(r):
    k = r.randint(0, 1)
    if k == 0:
        pre = "const (\n\tA = iota\n\tB\n\t_\n\tD\n)"
        code = prog(f"{P}(A, B, D)", pre)
    else:
        pre = "const (\n\tKB = 1 << (10 * (iota + 1))\n\tMB\n)"
        code = prog(f"{P}(MB / KB)", pre)
    return out(code, why="iota hər const sətrində 1 artır; _ dəyəri buraxır.")


def a_recursion(r):
    n = r.randint(1000, 99999)
    pre = "func f(n int) int {\n\tif n == 0 {\n\t\treturn 0\n\t}\n\treturn n%10 + f(n/10)\n}"
    return out(prog(f"{P}(f({n}))", pre))


def a_embed(r):
    pre = ('type Animal struct{ Name string }\n\nfunc (a Animal) Speak() string { return a.Name + ": ..." }\n\n'
           'type Dog struct {\n\tAnimal\n}\n\nfunc (d Dog) Speak() string { return d.Name + ": hav" }')
    k = r.randint(0, 1)
    body = ['d := Dog{Animal{"Toplan"}}\nfmt.Println(d.Speak(), "|", d.Animal.Speak())', 'd := Dog{Animal{"Rex"}}\nvar a Animal = d.Animal\nfmt.Println(a.Speak())'][k]
    return out(prog(body), why="Daxil edilmiş (embedded) struct-ın metodları üst struct-da eyni adlı metodla kölgələnə bilər.")


def a_bits(r):
    a, b = r.randint(5, 60), r.randint(1, 15)
    op = r.choice(["&", "|", "^", "&^", "<<", ">>"])
    if op in ("<<", ">>"):
        b = r.randint(1, 3)
    return out(prog(f"{P}({a} {op} {b})"), why="&^ — bit təmizləmə (AND NOT) operatorudur.")


def af_num(r):
    t = r.randint(2, 6)
    pre = "func f(n int) int {\n\tif n <= 1 {\n\t\treturn 1\n\t}\n\treturn n * f(n-1)\n}"
    return fill(prog(f"{P}(f(___) % 7)", pre), [str(t)] + [str(x) for x in range(0, 9) if x != t][:4], space=[str(x) for x in range(0, 12) if x != t],
                ask="Proqramın çıxışı «{out}» olması üçün ___ yerinə hansı tam ədəd yazılmalıdır?")


BEGIN_C = [("arith", b_arith), ("float", b_float), ("str", b_string), ("loop", b_loop), ("if", b_if), ("sw", b_switch), ("sl", b_slice),
           ("multi", b_multi), ("fop", bf_op), ("fcmp", bf_cmp)]
BEGIN_O = [("arith", b_arith), ("loop", b_loop), ("num", bo_num), ("while", bo_while), ("multi", b_multi), ("sl", b_slice)]
MID_C = [("defer", m_defer), ("map", m_map), ("mp", m_map_print), ("struct", m_struct), ("rc", m_range_copy), ("clo", m_closure),
         ("strs", m_strings), ("rune", m_rune), ("conv", m_strconv), ("err", m_error), ("fkw", mf_kw)]
MID_O = [("map", m_map), ("clo", m_closure), ("rune", m_rune), ("conv", m_strconv), ("sl", mo_slice), ("rc", m_range_copy)]
ADV_C = [("iface", a_interface), ("dl", a_defer_loop), ("sh", a_shadow), ("app", a_append_alias), ("gor", a_goroutine), ("ch", a_channel),
         ("iota", a_iota), ("emb", a_embed), ("rec", a_recursion), ("bits", a_bits), ("fnum", af_num)]
ADV_O = [("iface", a_interface), ("gor", a_goroutine), ("ch", a_channel), ("rec", a_recursion), ("bits", a_bits), ("fnum", af_num), ("sh", a_shadow)]

K_BEGIN = mcqs([
    ("Go proqramının icrası hansı paket və funksiyadan başlayır?", "main paketindəki main() funksiyası", ["start paketindəki run()", "app paketindəki init()", "main paketindəki start()", "go paketindəki main()"]),
    ("Funksiya daxilində qısa dəyişən elanı hansı operatorla aparılır?", ":=", ["=", "<-", "=>", "::="]),
    ("Go-da dövr üçün hansı açar söz var?", "yalnız for", ["for və while", "while və do", "loop", "for, while və foreach"]),
    ("Elementlərin sayını (slice, string, map) hansı funksiya qaytarır?", "len()", ["size()", "count()", "length()", "cap()"]),
    ("İstifadə olunmayan import Go-da nəyə səbəb olur?", "kompilyasiya xətasına", ["xəbərdarlığa", "heç nəyə", "icra zamanı xətaya", "proqramın yavaşlamasına"]),
    ("Go-da dəyişənin sıfır (zero) dəyəri int üçün nədir?", "0", ["nil", "undefined", "-1", "təsadüfi"]),
    ("String tipinin sıfır dəyəri nədir?", "\"\" (boş sətir)", ["nil", "\" \"", "\"0\"", "undefined"]),
    ("Kodun formatlanması üçün standart alət hansıdır?", "gofmt", ["golint", "go fix", "prettier", "go vet"]),
    ("Paketdən kənarda görünən (export olunan) adlar necə yazılır?", "böyük hərflə başlayır", ["public açar sözü ilə", "_ ilə başlayır", "export açar sözü ilə", "kiçik hərflə başlayır"]),
    ("Slice-a element əlavə edən daxili funksiya hansıdır?", "append()", ["push()", "add()", "insert()", "extend()"]),
])
K_MID = mcqs([
    ("defer açar sözü nə edir?", "çağırışı funksiya bitənə qədər təxirə salır", ["funksiyanı paralel işlədir", "funksiyanı ləğv edir", "dəyişəni silir", "xətanı tutur"]),
    ("Go-da xətalar adətən necə qaytarılır?", "funksiyanın son qaytarma dəyəri kimi error tipində", ["istisna (exception) atmaqla", "qlobal dəyişənə yazmaqla", "panic ilə həmişə", "-1 qaytarmaqla"]),
    ("nil map-ə yazmağa cəhd edəndə nə baş verir?", "panic", ["yeni map avtomatik yaradılır", "heç nə", "kompilyasiya xətası", "dəyər nəzərə alınmır"]),
    ("Göstərici qəbuledicili (pointer receiver) metodun üstünlüyü nədir?", "struktur kopyalanmır və metod onu dəyişə bilir", ["metod statik olur", "metod paralel işləyir", "metod gizli olur", "fərqi yoxdur"]),
    ("make funksiyası hansı tiplər üçün istifadə olunur?", "slice, map və channel", ["struct və interface", "yalnız massivlər", "bütün tiplər", "yalnız string"]),
    ("Interfeysin implementasiyası Go-da necə göstərilir?", "heç necə — lazımi metodları olan tip avtomatik uyğun gəlir", ["implements açar sözü ilə", "extends açar sözü ilə", "@interface annotasiyası ilə", "struct-a interfeys adı yazmaqla"]),
    ("Boş interfeys (interface{} və ya any) nəyi saxlaya bilər?", "istənilən tipdə dəyəri", ["yalnız nil", "yalnız struct", "yalnız ədədləri", "heç nəyi"]),
    ("go mod init əmri nə edir?", "yeni modul yaradır (go.mod faylı)", ["paketi yükləyir", "proqramı kompilyasiya edir", "testləri işlədir", "kodu formatlayır"]),
])
K_ADV = mcqs([
    ("Goroutine nədir?", "Go runtime tərəfindən idarə olunan yüngül icra axını", ["əməliyyat sisteminin prosesi", "xüsusi kolleksiya tipi", "xəta növü", "paket meneceri"]),
    ("Buferi olmayan kanala göndərmə (ch <- v) nə vaxt tamamlanır?", "başqa goroutine dəyəri qəbul edəndə", ["dərhal", "kanal bağlananda", "proqram bitəndə", "heç vaxt"]),
    ("select ifadəsi nə edir?", "bir neçə kanal əməliyyatından hazır olanını gözləyib seçir", ["massivdən element seçir", "SQL sorğusu icra edir", "goroutine-i dayandırır", "kanalı bağlayır"]),
    ("Bağlanmış kanaldan oxuma nə qaytarır?", "tipin sıfır dəyərini və ok = false", ["panic", "son göndərilmiş dəyəri təkrar", "bloklanır", "kompilyasiya xətası"]),
    ("context paketinin əsas məqsədi nədir?", "ləğvetmə siqnallarını, son tarixləri və sorğu dəyərlərini goroutine-lər arasında ötürmək", ["faylları oxumaq", "JSON emalı", "şəbəkə soketi açmaq", "yaddaşı təmizləmək"]),
    ("recover() funksiyası harada işləyir?", "yalnız defer edilmiş funksiyanın daxilində", ["istənilən yerdə", "yalnız main-də", "yalnız goroutine-də", "yalnız init-də"]),
    ("go vet aləti nə edir?", "koddakı şübhəli konstruksiyaları statik analiz edir", ["kodu formatlayır", "asılılıqları yükləyir", "testləri işlədir", "binar fayl yaradır"]),
    ("-race bayrağı ilə test/işə salma nəyi aşkar edir?", "verilənlər yarışını (data race)", ["yaddaş sızmasını", "sonsuz dövrləri", "kompilyasiya xətalarını", "istifadə olunmayan dəyişənləri"]),
])
BEGIN_C += K_BEGIN
MID_C += K_MID
ADV_C += K_ADV
LEVELS = {"beginner": (BEGIN_C, BEGIN_O), "intermediate": (MID_C, MID_O), "advanced": (ADV_C, ADV_O)}
