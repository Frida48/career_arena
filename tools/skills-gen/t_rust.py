"""Rust: kod şablonları (rustc ilə real icra) və bilik sualları."""
from skcore import Bad, mcqs

L = "rust"
WORDS = ["rust", "kitab", "dunya", "proqram", "alma", "server", "telefon", "baki", "masa", "qelem"]


def prog(body, pre=""):
    body = "\n".join("    " + l if l else "" for l in body.strip("\n").split("\n"))
    return (pre.strip("\n") + "\n\n" if pre else "") + f"fn main() {{\n{body}\n}}"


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
    a, b, c = r.randint(7, 40), r.randint(2, 9), r.randint(1, 9)
    op = r.choice(["/", "%", "*"])
    code = prog(f"let a = {a};\nlet b = {b};\nprintln!(\"{{}}\", a {op} b + {c});")
    muts = [prog(f"println!(\"{{}}\", {a} {o} {b} + {c});") for o in ["/", "%", "*", "-"] if o != op] + [prog(f"println!(\"{{}}\", {a} {op} ({b} + {c}));")]
    return out(code, muts)


def b_float(r):
    a, b = r.randint(7, 30), r.choice([2, 4, 5, 8])
    code = prog(f"let x = {a} / {b};\nlet y = {a} as f64 / {b} as f64;\nprintln!(\"{{}} {{}}\", x, y);")
    return out(code, muts=[prog(f'println!("{{}} {{}}", {a / b}, {a / b});'), prog(f'println!("{{}} {{}}", {a // b}, {a // b});')],
               why="Tam ədədlərin bölünməsi tamdır; as f64 ilə həqiqi ədədə çevirmək lazımdır.")


def b_mut(r):
    a, b = r.randint(1, 9), r.randint(1, 9)
    code = prog(f"let mut x = {a};\nx += {b};\nlet x = x * 2;\nlet y = {{\n    let x = x + 1;\n    x * 10\n}};\nprintln!(\"{{}} {{}}\", x, y);")
    return out(code, why="let ilə eyni adda yeni dəyişən köhnəsini kölgələyir (shadowing); blok son ifadənin dəyərini qaytarır.")


def b_loop(r):
    a, b = r.randint(0, 3), r.randint(6, 12)
    k = r.randint(0, 1)
    rng = f"{a}..{b}" if k == 0 else f"{a}..={b}"
    code = prog(f"let mut t = 0;\nfor i in {rng} {{\n    t += i;\n}}\nprintln!(\"{{}}\", t);")
    alt = f"{a}..={b}" if k == 0 else f"{a}..{b}"
    muts = [prog(f"let mut t = 0;\nfor i in {alt} {{\n    t += i;\n}}\nprintln!(\"{{}}\", t);"), prog(f"let mut t = 0;\nfor i in {a + 1}..{b} {{\n    t += i;\n}}\nprintln!(\"{{}}\", t);")]
    return out(code, muts, why="a..b son ədədi daxil etmir, a..=b isə daxil edir.")


def b_if_expr(r):
    x = r.randint(-5, 25)
    a, b = sorted(r.sample(range(0, 20), 2))
    code = prog(f'let x = {x};\nlet s = if x > {b} {{ "A" }} else if x > {a} {{ "B" }} else if x == {a} {{ "C" }} else {{ "D" }};\nprintln!("{{}}", s);')
    return out(code, extra=["A", "B", "C", "D", "AB"], why="Rust-da if ifadədir və dəyər qaytarır.")


def b_match(r):
    v = r.randint(0, 12)
    code = prog(f'let v = {v};\nlet s = match v {{\n    0 => "sıfır",\n    1 | 2 | 3 => "kiçik",\n    4..=9 => "orta",\n    _ => "böyük",\n}};\nprintln!("{{}}", s);')
    return out(code, extra=["sıfır", "kiçik", "orta", "böyük"], why="match bütün halları əhatə etməlidir; _ qalan hallardır.")


def b_vec(r):
    xs = r.sample(range(1, 30), 5)
    v = r.randint(30, 60)
    k = r.randint(0, 1)
    lst = ", ".join(map(str, xs))
    if k == 0:
        code = prog(f"let mut v = vec![{lst}];\nv.push({v});\nv.remove(0);\nprintln!(\"{{}} {{}}\", v.len(), v[0]);")
    else:
        code = prog(f"let v = vec![{lst}];\nlet s: i32 = v.iter().sum();\nprintln!(\"{{}} {{:?}}\", s, &v[1..3]);")
    return out(code)


def b_string(r):
    w = r.choice(WORDS)
    i, j = sorted(r.sample(range(len(w) + 1), 2))
    if j - i < 2:
        raise Bad
    code = prog(f'let s = String::from("{w}");\nprintln!("{{}} {{}}", &s[{i}..{j}], s.len());')
    muts = [prog(f'let s = String::from("{w}");\nprintln!("{{}} {{}}", &s[{i}..{min(j + 1, len(w))}], s.len());'), prog(f'let s = String::from("{w}");\nprintln!("{{}} {{}}", &s[{i + 1}..{j}], s.len());')]
    return out(code, muts)


def bf_op(r):
    a, b = r.randint(10, 30), r.randint(3, 7)
    ops = ["+", "-", "*", "/", "%"]
    op = r.choice(ops)
    return fill(prog(f"let (a, b) = ({a}, {b});\nprintln!(\"{{}}\", a ___ b);"), [op] + [o for o in ops if o != op])


def bf_range(r):
    a, b = r.randint(1, 4), r.randint(6, 10)
    code = prog(f"let mut c = 0;\nfor _ in ___ {{\n    c += 1;\n}}\nprintln!(\"{{}}\", c);")
    return fill(code, [f"{a}..{b}", f"{a}..={b}", f"{a - 1}..{b}", f"{a + 1}..={b}", f"0..{b}"])


def bo_num(r):
    a, b, c = r.randint(2, 9), r.randint(2, 9), r.randint(2, 5)
    return out(prog(f"let mut x = {a};\nx += {b};\nx *= {c};\nx %= 7;\nprintln!(\"{{}}\", x);"))


def bo_while(r):
    n = r.randint(20, 90)
    d = r.choice([2, 3])
    return out(prog(f"let mut n = {n};\nlet mut k = 0;\nwhile n > 0 {{\n    n /= {d};\n    k += 1;\n}}\nprintln!(\"{{}}\", k);"))


# ======================= ORTA =======================
def m_option(r):
    xs = r.sample(range(1, 30), 5)
    t = r.choice([xs[2], 99])
    code = prog(f"let v = vec![{', '.join(map(str, xs))}];\nlet r = v.iter().position(|&x| x == {t});\nmatch r {{\n    Some(i) => println!(\"tapıldı {{}}\", i),\n    None => println!(\"yoxdur\"),\n}}")
    return out(code, extra=["yoxdur", "tapıldı 0", "tapıldı 1", "tapıldı 2", "tapıldı 3", "tapıldı 5"], why="position Option<usize> qaytarır: tapılmasa None.")


def m_result(r):
    s = r.choice(["42", "abc", "7", "-3", "1x"])
    code = prog(f'let r: Result<i32, _> = "{s}".parse::<i32>();\nlet v = r.unwrap_or(-1);\nprintln!("{{}}", v * 2);')
    return out(code, why="parse uğursuz olarsa Err qaytarır, unwrap_or isə bu halda verilmiş dəyəri istifadə edir.")


def m_iter(r):
    xs = r.sample(range(1, 15), 6)
    m = r.choice([2, 3])
    code = prog(f"let v = vec![{', '.join(map(str, xs))}];\nlet r: Vec<i32> = v.iter().filter(|&&x| x % {m} == 0).map(|x| x * x).collect();\nprintln!(\"{{:?}}\", r);")
    muts = [prog(f"let v = vec![{', '.join(map(str, xs))}];\nlet r: Vec<i32> = v.iter().filter(|&&x| x % {m} != 0).map(|x| x * x).collect();\nprintln!(\"{{:?}}\", r);"),
            prog(f"let v = vec![{', '.join(map(str, xs))}];\nlet r: Vec<i32> = v.iter().filter(|&&x| x % {m} == 0).map(|x| x * 2).collect();\nprintln!(\"{{:?}}\", r);")]
    return out(code, muts)


def m_struct_impl(r):
    a, b = r.randint(1, 9), r.randint(1, 9)
    pre = ("struct Rect {\n    w: u32,\n    h: u32,\n}\n\nimpl Rect {\n    fn area(&self) -> u32 {\n        self.w * self.h\n    }\n    fn grow(&mut self, d: u32) {\n        self.w += d;\n        self.h += d;\n    }\n}")
    code = prog(f"let mut r = Rect {{ w: {a}, h: {b} }};\nlet before = r.area();\nr.grow(1);\nprintln!(\"{{}} {{}}\", before, r.area());", pre)
    return out(code)


def m_hashmap(r):
    w = r.choice(["banana", "mississippi", "abracadabra", "programming", "kakadu"])
    code = prog(f'let mut m = HashMap::new();\nfor ch in "{w}".chars() {{\n    *m.entry(ch).or_insert(0) += 1;\n}}\nlet mx = m.values().max().unwrap();\nprintln!("{{}} {{}}", m.len(), mx);',
                pre="use std::collections::HashMap;")
    return out(code, why="entry(...).or_insert(0) açar yoxdursa 0 ilə yaradır və dəyərə dəyişkən istinad qaytarır.")


def m_ownership(r):
    w = r.choice(WORDS)
    k = r.randint(0, 1)
    if k == 0:
        pre = "fn take_len(s: &String) -> usize {\n    s.len()\n}"
        code = prog(f'let s = String::from("{w}");\nlet n = take_len(&s);\nlet t = s.clone() + "!";\nprintln!("{{}} {{}} {{}}", s, n, t);', pre)
    else:
        pre = "fn add_ex(mut s: String) -> String {\n    s.push('!');\n    s\n}"
        code = prog(f'let s = String::from("{w}");\nlet t = add_ex(s);\nlet u = add_ex(t.clone());\nprintln!("{{}} {{}}", t, u);', pre)
    return out(code, why="& ilə ötürmə sahibliyi vermir (borrow); dəyərlə ötürmədə sahiblik funksiyaya keçir.")


def m_chars(r):
    w = r.choice(["Bakı", "gül", "şəhər", "Gəncə", "üzüm", "çay"])
    code = prog(f'let s = "{w}";\nprintln!("{{}} {{}}", s.len(), s.chars().count());')
    return out(code, why="len() baytların, chars().count() isə simvolların sayıdır (UTF-8).")


def m_enum(r):
    a = r.randint(2, 9)
    pre = "enum Shape {\n    Circle(u32),\n    Square(u32),\n    Rect(u32, u32),\n}\n\nfn area(s: &Shape) -> u32 {\n    match s {\n        Shape::Circle(r) => 3 * r * r,\n        Shape::Square(a) => a * a,\n        Shape::Rect(w, h) => w * h,\n    }\n}"
    b = r.randint(2, 9)
    code = prog(f"let v = vec![Shape::Square({a}), Shape::Rect({a}, {b}), Shape::Circle({b})];\nlet t: u32 = v.iter().map(area).sum();\nprintln!(\"{{}}\", t);", pre)
    return out(code)


def mf_method(r):
    xs = r.sample(range(1, 20), 5)
    meths = ["iter().max().unwrap()", "iter().min().unwrap()", "len()", "iter().sum::<i32>()", "first().unwrap()"]
    m = r.choice(meths)
    return fill(prog(f"let v = vec![{', '.join(map(str, xs))}];\nprintln!(\"{{}}\", v.___);"), [m] + [x for x in meths if x != m])


def mo_fold(r):
    xs = r.sample(range(1, 9), 4)
    return out(prog(f"let v = vec![{', '.join(map(str, xs))}];\nlet r = v.iter().fold(0, |acc, x| acc * 10 + x);\nprintln!(\"{{}}\", r);"))


# ======================= İRƏLİ =======================
def a_trait(r):
    a, b = r.randint(2, 9), r.randint(2, 9)
    pre = ("trait Area {\n    fn area(&self) -> u32;\n    fn describe(&self) -> String {\n        format!(\"S{}\", self.area())\n    }\n}\n\n"
           "struct Sq(u32);\nstruct Rc(u32, u32);\n\nimpl Area for Sq {\n    fn area(&self) -> u32 { self.0 * self.0 }\n}\n\n"
           "impl Area for Rc {\n    fn area(&self) -> u32 { self.0 * self.1 }\n    fn describe(&self) -> String { String::from(\"R\") }\n}")
    code = prog(f"let v: Vec<Box<dyn Area>> = vec![Box::new(Sq({a})), Box::new(Rc({a}, {b}))];\nlet s: String = v.iter().map(|x| x.describe()).collect();\nprintln!(\"{{}}\", s);", pre)
    return out(code, why="Trait-in defolt metodu tip tərəfindən yenidən təyin oluna bilər; dyn Trait dinamik çağırışdır.")


def a_closure(r):
    a, k = r.randint(1, 5), r.randint(2, 4)
    code = prog(f"let mut c = {a};\nlet mut inc = || {{ c += {k}; c }};\ninc();\nlet x = inc();\nprintln!(\"{{}} {{}}\", x, c);")
    return out(code, why="FnMut closure tutduğu dəyişəni dəyişir; closure istifadə olunduqdan sonra c yenidən oxuna bilər.")


def a_lifetimes(r):
    w1, w2 = r.sample(WORDS, 2)
    pre = "fn longest<'a>(a: &'a str, b: &'a str) -> &'a str {\n    if a.len() >= b.len() { a } else { b }\n}"
    code = prog(f'let x = "{w1}";\nlet y = "{w2}";\nprintln!("{{}}", longest(x, y));', pre)
    return out(code, extra=[w1, w2, w1 + w2, "xəta: lifetime"], why="Lifetime parametri qaytarılan istinadın arqumentlərdən birindən uzun yaşamadığını bildirir.")


def a_overflow(r):
    k = r.randint(0, 2)
    body = ["let x: u8 = 250;\nprintln!(\"{}\", x.wrapping_add(10));", "let x: u8 = 250;\nprintln!(\"{:?}\", x.checked_add(10));",
            "let x: u8 = 250;\nprintln!(\"{}\", x.saturating_add(10));"][k]
    return out(prog(body), extra=["4", "260", "255", "None", "Some(4)", "Some(260)"],
               why="wrapping_* modul üzrə dövr edir, checked_* daşmada None qaytarır, saturating_* isə tipin həddində dayanır.")


def a_rc(r):
    n = r.randint(1, 3)
    code = prog("let a = Rc::new(5);\n" + "".join(f"let b{i} = Rc::clone(&a);\n" for i in range(n)) +
                "{\n    let _c = Rc::clone(&a);\n    print!(\"{} \", Rc::strong_count(&a));\n}\nprintln!(\"{}\", Rc::strong_count(&a));", pre="use std::rc::Rc;")
    return out(code, why="Rc istinad sayğacı saxlayır; blokdan çıxan surət sayğacı azaldır.")


def a_iter_adv(r):
    xs = r.sample(range(1, 20), 6)
    code = prog(f"let v = vec![{', '.join(map(str, xs))}];\nlet r: i32 = v.iter().enumerate().filter(|(i, _)| i % 2 == 1).map(|(_, x)| x).sum();\nlet m = v.iter().skip(2).take(3).max().unwrap();\nprintln!(\"{{}} {{}}\", r, m);")
    return out(code)


def a_recursion(r):
    n = r.randint(5, 20)
    pre = "fn f(n: u64) -> u64 {\n    match n {\n        0 | 1 => n,\n        _ => f(n - 1) + f(n - 2),\n    }\n}"
    return out(prog(f"println!(\"{{}}\", f({n}));", pre))


def a_sort(r):
    ws = r.sample(["kiwi", "apple", "fig", "banana", "plum", "cherry", "date"], 5)
    code = prog(f"let mut v = vec![{', '.join(chr(34) + w + chr(34) for w in ws)}];\nv.sort_by(|a, b| b.len().cmp(&a.len()).then(a.cmp(b)));\nprintln!(\"{{}} {{}}\", v[0], v[v.len() - 1]);")
    return out(code)


def a_bits(r):
    a, b = r.randint(5, 60), r.randint(1, 15)
    op = r.choice(["&", "|", "^", "<<", ">>"])
    if op in ("<<", ">>"):
        b = r.randint(1, 3)
    return out(prog(f"println!(\"{{}}\", {a} {op} {b});"))


def af_kw(r):
    code = prog('let ___ v = vec![1, 2];\nv.push(3);\nprintln!("{:?}", v);')
    return fill(code, ["mut", "const", "static", "ref", "var"], ask="Proqramın kompilyasiya olunub «{out}» çap etməsi üçün ___ yerinə hansı açar söz yazılmalıdır?")


BEGIN_C = [("arith", b_arith), ("float", b_float), ("mut", b_mut), ("loop", b_loop), ("if", b_if_expr), ("match", b_match), ("vec", b_vec),
           ("str", b_string), ("fop", bf_op), ("frange", bf_range)]
BEGIN_O = [("arith", b_arith), ("loop", b_loop), ("num", bo_num), ("while", bo_while), ("vec", b_vec), ("mut", b_mut)]
MID_C = [("opt", m_option), ("res", m_result), ("iter", m_iter), ("struct", m_struct_impl), ("hm", m_hashmap), ("own", m_ownership),
         ("chars", m_chars), ("enum", m_enum), ("fm", mf_method)]
MID_O = [("hm", m_hashmap), ("struct", m_struct_impl), ("chars", m_chars), ("enum", m_enum), ("fold", mo_fold), ("res", m_result)]
ADV_C = [("trait", a_trait), ("clo", a_closure), ("life", a_lifetimes), ("ovf", a_overflow), ("rc", a_rc), ("it", a_iter_adv), ("sort", a_sort),
         ("fkw", af_kw), ("rec", a_recursion), ("bits", a_bits)]
ADV_O = [("trait", a_trait), ("clo", a_closure), ("rc", a_rc), ("it", a_iter_adv), ("rec", a_recursion), ("bits", a_bits), ("fold", mo_fold)]

K_BEGIN = mcqs([
    ("Rust-da dəyişən defolt olaraq necədir?", "dəyişdirilə bilməz (immutable)", ["dəyişdirilə bilən", "qlobal", "statik", "göstərici"]),
    ("Dəyişdirilə bilən dəyişən necə elan olunur?", "let mut x = 5;", ["var x = 5;", "let x = mut 5;", "mut let x = 5;", "let! x = 5;"]),
    ("Ekrana yazıb yeni sətrə keçən makro hansıdır?", "println!", ["print", "echo!", "console.log", "write"]),
    ("Rust layihələrini və paketlərini idarə edən alət hansıdır?", "cargo", ["npm", "pip", "rustup only", "make"]),
    ("Rust-da funksiya hansı açar sözlə təyin olunur?", "fn", ["func", "def", "function", "fun"]),
    ("32 bitlik işarəli tam ədəd tipi hansıdır?", "i32", ["int", "u32", "int32", "f32"]),
    ("Rust-da null dəyərinin əvəzinə adətən nə istifadə olunur?", "Option<T>", ["nil", "None tipi tək başına", "Null<T>", "void"]),
    ("Rust-da tək sətirlik şərh necə yazılır?", "// şərh", ["# şərh", "-- şərh", "<!-- şərh -->", "; şərh"]),
    ("Vektor yaratmaq üçün qısa makro hansıdır?", "vec!", ["list!", "array!", "Vec[]", "new![]"]),
    ("cargo run əmri nə edir?", "layihəni kompilyasiya edib işə salır", ["yalnız testləri işlədir", "paketi dərc edir", "kodu formatlayır", "asılılıqları silir"]),
])
K_MID = mcqs([
    ("Rust-da sahiblik (ownership) qaydasına görə hər dəyərin neçə sahibi ola bilər?", "eyni anda yalnız bir", ["istənilən sayda", "iki", "heç biri", "üç"]),
    ("Eyni anda neçə dəyişkən istinad (&mut) ola bilər?", "yalnız bir", ["istənilən sayda", "iki", "heç biri", "dəyişməz istinadlarla birlikdə istənilən sayda"]),
    ("String və &str arasındakı əsas fərq nədir?", "String sahibli və böyüyə bilən, &str isə sətir dilimi (istinad) dir", ["fərq yoxdur", "&str dəyişdirilə bilər", "String yalnız ASCII saxlayır", "&str heap-də saxlanılır həmişə"]),
    ("Result<T, E> tipi nə üçün istifadə olunur?", "uğurlu nəticəni (Ok) və ya xətanı (Err) qaytarmaq üçün", ["iki dəyəri birlikdə saxlamaq üçün", "dövr üçün", "yaddaş ayırmaq üçün", "thread yaratmaq üçün"]),
    ("? operatoru nə edir?", "Err (və ya None) olduqda funksiyadan dərhal xətanı qaytarır", ["dəyəri çap edir", "dəyəri null edir", "panic yaradır", "dəyəri klonlayır"]),
    ("clone() metodu nə edir?", "dəyərin dərin surətini yaradır", ["istinad yaradır", "sahibliyi köçürür", "dəyəri silir", "dəyəri çap edir"]),
    ("Copy trait-i olan tiplər (məs. i32) mənimsədiləndə nə baş verir?", "dəyər surətlənir, köhnə dəyişən istifadə oluna bilir", ["sahiblik köçür və köhnə dəyişən etibarsız olur", "kompilyasiya xətası", "istinad yaradılır", "dəyər silinir"]),
    ("impl bloku nə üçündür?", "tip üçün metodlar və trait reallaşdırmaları təyin etmək üçün", ["modul idxal etmək üçün", "makro yaratmaq üçün", "dəyişən elan etmək üçün", "thread yaratmaq üçün"]),
])
K_ADV = mcqs([
    ("Box<T> nə üçün istifadə olunur?", "dəyəri heap-də saxlamaq üçün sahibli göstərici", ["istinad sayını saxlamaq üçün", "thread-lər arasında paylaşmaq üçün", "dəyəri dəyişməz etmək üçün", "dəyəri kopyalamaq üçün"]),
    ("Rc<T> ilə Arc<T> arasındakı fərq nədir?", "Arc atomar sayğac istifadə edir və thread-lər arasında təhlükəsizdir", ["fərq yoxdur", "Rc thread-təhlükəsizdir", "Arc dəyəri dəyişdirməyə imkan verir", "Rc heap istifadə etmir"]),
    ("RefCell<T> nə imkan verir?", "borc yoxlamasını icra zamanına keçirərək daxili dəyişkənlik (interior mutability)", ["dəyəri thread-lər arasında paylaşmaq", "dəyəri heap-də saxlamaq", "dəyəri kompilyasiya zamanı hesablamaq", "dəyəri seriallaşdırmaq"]),
    ("unsafe blokda nə etmək olar?", "xam göstəriciləri istifadə etmək, unsafe funksiyaları çağırmaq və s.", ["borc yoxlayıcısını tamamilə söndürmək", "tipləri yoxlamamaq", "sahiblik qaydalarını ləğv etmək", "kompilyasiyanı sürətləndirmək"]),
    ("Send və Sync trait-ləri nəyi bildirir?", "tipin thread-lər arasında ötürülə və paylaşıla bilməsini", ["tipin kopyalana bilməsini", "tipin çap oluna bilməsini", "tipin müqayisə oluna bilməsini", "tipin seriallaşdırıla bilməsini"]),
    ("Mutex<T>-in lock() metodu nə qaytarır?", "LockResult içində MutexGuard — scope-dan çıxanda kilid avtomatik açılır", ["T dəyərini birbaşa", "bool", "thread identifikatoru", "heç nə"]),
    ("Lifetime annotasiyası ('a) nəyi ifadə edir?", "istinadların bir-birinə nisbətən nə qədər yaşadığını", ["dəyişənin tipini", "funksiyanın icra müddətini", "thread-in ömrünü", "yaddaşın ölçüsünü"]),
    ("trait obyektində (dyn Trait) metod çağırışı necə həyata keçirilir?", "vtable vasitəsilə dinamik (icra zamanı)", ["kompilyasiya zamanı statik", "makro vasitəsilə", "refleksiya ilə", "interpretator ilə"]),
])
BEGIN_C += K_BEGIN
MID_C += K_MID
ADV_C += K_ADV
LEVELS = {"beginner": (BEGIN_C, BEGIN_O), "intermediate": (MID_C, MID_O), "advanced": (ADV_C, ADV_O)}
