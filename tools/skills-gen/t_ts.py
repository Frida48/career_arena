"""TypeScript: kod şablonları. Hər proqram tsc --strict ilə yoxlanır (tip xətası olan variant «işləmir» sayılır)
və node ilə icra olunur."""
from skcore import Bad, mcqs

L = "ts"
WORDS = ["typescript", "kitab", "dunya", "proqram", "alma", "server", "telefon", "baki"]
NAMES = ["Ali", "Leyla", "Murad", "Aysel", "Kamran", "Nigar"]


def out(code, muts=(), extra=(), why="", ask=None):
    d = dict(kind="out", lang=L, code=code.strip("\n"), muts=[m.strip("\n") for m in muts], extra=list(extra), why=why)
    if ask:
        d["ask"] = ask
    return d


def fill(code, cands, space=(), why="", ask=None):
    d = dict(kind="fill", lang=L, code=code.strip("\n"), cands=list(cands), space=list(space), why=why)
    if ask:
        d["ask"] = ask
    return d


# ======================= BAŞLANĞIC =======================
def b_arith(r):
    a, b, c = r.randint(7, 40), r.randint(2, 9), r.randint(1, 9)
    op = r.choice(["%", "*", "-"])
    code = f"const a: number = {a};\nconst b: number = {b};\nconsole.log(a {op} b + {c});"
    muts = [f"console.log({a} {o} {b} + {c});" for o in ["%", "*", "-", "/"] if o != op]
    return out(code, muts)


def b_types(r):
    vals = [('42', 'number'), ('"42"', 'string'), ('true', 'boolean'), ('[1, 2]', 'object'), ('null', 'object'), ('undefined', 'undefined')]
    (a, _), (b, _) = r.sample(vals, 2)
    code = f"const x: unknown = {a};\nconst y: unknown = {b};\nconsole.log(typeof x, typeof y);"
    pool = ["number", "string", "boolean", "object", "undefined", "array", "null", "unknown"]
    extra = [f"{p} {q}" for p in pool for q in pool]
    r.shuffle(extra)
    return out(code, extra=extra[:30], why="typeof icra zamanı JavaScript tipini qaytarır; TypeScript tipləri icra zamanı yoxdur.")


def b_string(r):
    w = r.choice(WORDS)
    i, j = sorted(r.sample(range(len(w)), 2))
    code = f'const s: string = "{w}";\nconsole.log(s.length, s.slice({i}, {j}).toUpperCase());'
    muts = [f'console.log({len(w)}, "{w}".slice({i}, {j + 1}).toUpperCase());', f'console.log({len(w) - 1}, "{w}".slice({i}, {j}).toUpperCase());']
    return out(code, muts)


def b_loop(r):
    a, b, st = r.randint(0, 3), r.randint(6, 12), r.choice([1, 2, 3])
    code = f"let t: number = 0;\nfor (let i = {a}; i < {b}; i += {st}) {{\n  t += i;\n}}\nconsole.log(t);"
    muts = [f"let t = 0;\nfor (let i = {a}; i <= {b}; i += {st}) t += i;\nconsole.log(t);", f"let t = 0;\nfor (let i = {a + 1}; i < {b}; i += {st}) t += i;\nconsole.log(t);"]
    return out(code, muts)


def b_array(r):
    xs = r.sample(range(1, 30), 5)
    v = r.randint(30, 60)
    code = f"const a: number[] = {xs};\na.push({v});\nconst first = a.shift();\nconsole.log(a.length, first, a[0]);"
    return out(code)


def b_enum(r):
    st = r.choice([0, 1, 5, 10])
    code = f"enum Status {{\n  Gozleyir{' = ' + str(st) if st else ''},\n  Aktiv,\n  Bagli,\n}}\nconsole.log(Status.Bagli, Status[Status.Aktiv]);"
    return out(code, extra=[f"{st + 2} Aktiv", f"{st + 1} Aktiv", f"Bagli {st + 1}", f"{st + 2} {st + 1}", "2 Aktiv"],
               why="Rəqəmli enum üzvləri əvvəlkindən 1 artaraq dəyər alır; Status[dəyər] isə adı qaytarır (tərs xəritə).")


def b_func(r):
    a, b = r.randint(2, 9), r.randint(2, 6)
    code = f"function f(x: number, y: number = {b}, z?: number): number {{\n  return x * y + (z ?? 1);\n}}\nconsole.log(f({a}), f({a}, {a}), f({a}, undefined, 0));"
    return out(code, why="Defolt parametr undefined ötürüləndə də işləyir; ?? null/undefined üçün sağ tərəfi seçir.")


def bf_type(r):
    v = r.choice([("42", "number"), ('"salam"', "string"), ("true", "boolean")])
    code = f"const x: ___ = {v[0]};\nconsole.log(x);"
    cands = [v[1]] + [t for t in ["number", "string", "boolean", "null", "never"] if t != v[1]]
    return fill(code, cands, ask="Kodun tip xətası olmadan kompilyasiya olunub «{out}» çap etməsi üçün ___ yerinə hansı tip yazılmalıdır?")


def bf_op(r):
    a, b = r.randint(10, 30), r.randint(3, 7)
    ops = ["+", "-", "*", "%", "**"]
    op = r.choice(ops)
    return fill(f"const a: number = {a}, b: number = {b};\nconsole.log(a ___ b);", [op] + [o for o in ops if o != op])


def bo_num(r):
    a, b, c = r.randint(2, 9), r.randint(2, 9), r.randint(2, 5)
    return out(f"let x: number = {a};\nx += {b};\nx *= {c};\nx %= 7;\nconsole.log(x);")


def bo_while(r):
    n = r.randint(20, 90)
    d = r.choice([2, 3])
    return out(f"let n: number = {n}, k: number = 0;\nwhile (n > 0) {{\n  n = Math.floor(n / {d});\n  k++;\n}}\nconsole.log(k);")


# ======================= ORTA =======================
def m_interface(r):
    a, b = r.randint(18, 40), r.randint(1, 9)
    n = r.choice(NAMES)
    code = (f"interface User {{\n  name: string;\n  age: number;\n  email?: string;\n}}\n\nfunction describe(u: User): string {{\n  return `${{u.name}}:${{u.age + {b}}}:${{u.email ?? \"yox\"}}`;\n}}\n\n"
            f"const u: User = {{ name: \"{n}\", age: {a} }};\nconsole.log(describe(u));")
    return out(code)


def m_union(r):
    xs = [r.choice([r.randint(1, 20), r.choice(WORDS)]) for _ in range(5)]
    lit = ", ".join(f'"{x}"' if isinstance(x, str) else str(x) for x in xs)
    code = (f"function size(v: number | string): number {{\n  if (typeof v === \"string\") {{\n    return v.length;\n  }}\n  return v * 2;\n}}\n\n"
            f"const items: (number | string)[] = [{lit}];\nconsole.log(items.map(size).reduce((s, x) => s + x, 0));")
    return out(code, why="typeof ilə yoxlama tipi daraldır (narrowing): blokda v string sayılır.")


def m_generic(r):
    xs = r.sample(range(1, 30), 4)
    ws = r.sample(WORDS, 3)
    code = (f"function last<T>(arr: T[]): T | undefined {{\n  return arr[arr.length - 1];\n}}\n\n"
            f"const a = last({xs});\nconst b = last({ws});\nconst c = last<number>([]);\nconsole.log(a, b, c);")
    return out(code)


def m_class(r):
    a, b = r.randint(1, 9), r.randint(1, 9)
    code = (f"class Counter {{\n  private n: number;\n  constructor(start: number) {{\n    this.n = start;\n  }}\n  add(k: number): this {{\n    this.n += k;\n    return this;\n  }}\n  get value(): number {{\n    return this.n;\n  }}\n}}\n\n"
            f"const c = new Counter({a});\nconst d = c;\nc.add({b}).add(1);\nconsole.log(c.value, d.value);")
    return out(code, extra=[f"{a + b + 1} {a}", f"{a + b} {a + b}", f"{a} {a}"], why="Obyektlər istinadla mənimsədilir.")


def m_tuple(r):
    a, b = r.randint(1, 9), r.randint(1, 9)
    n = r.choice(NAMES)
    code = f'const t: [string, number, boolean] = ["{n}", {a}, false];\nconst [name, num] = t;\nconst arr = [...t, {b}];\nconsole.log(name.length + num, arr.length);'
    return out(code)


def m_record(r):
    w = r.choice(["banana", "mississippi", "abracadabra", "programming"])
    code = f'const m: Record<string, number> = {{}};\nfor (const ch of "{w}") {{\n  m[ch] = (m[ch] ?? 0) + 1;\n}}\nconsole.log(Object.keys(m).length, Math.max(...Object.values(m)));'
    return out(code)


def m_readonly(r):
    xs = r.sample(range(1, 9), 3)
    code = f"const a: readonly number[] = {xs};\nconst b = [...a];\nb.push(0);\nconsole.log(a.length, b.length);"
    return out(code)


def mf_kw(r):
    code = "interface Shape {\n  area(): number;\n}\n\nclass Sq ___ Shape {\n  constructor(private s: number) {}\n  area(): number {\n    return this.s * this.s;\n  }\n}\n\nconsole.log(new Sq(3).area());"
    return fill(code, ["implements", "extends", "inherits", "uses", "with"], ask="Kodun xətasız kompilyasiya olunub «{out}» çap etməsi üçün ___ yerinə hansı açar söz yazılmalıdır?")


def mo_reduce(r):
    xs = r.sample(range(1, 10), 4)
    return out(f"const a: number[] = {xs};\nconsole.log(a.reduce((s: number, x: number, i: number) => s + x * i, 0));")


# ======================= İRƏLİ =======================
def a_keyof(r):
    a, b = r.randint(1, 9), r.randint(1, 9)
    code = (f"interface P {{\n  x: number;\n  y: number;\n  label: string;\n}}\n\nfunction get<T, K extends keyof T>(obj: T, key: K): T[K] {{\n  return obj[key];\n}}\n\n"
            f"const p: P = {{ x: {a}, y: {b}, label: \"nöqtə\" }};\nconst k: keyof P = \"y\";\nconsole.log(get(p, \"x\") + get(p, k as \"y\"), get(p, \"label\").length);")
    return out(code)


def a_discriminated(r):
    a, b = r.randint(2, 9), r.randint(2, 9)
    code = (f"type Shape =\n  | {{ kind: \"sq\"; s: number }}\n  | {{ kind: \"rect\"; w: number; h: number }}\n  | {{ kind: \"tri\"; b: number; h: number }};\n\n"
            f"function area(s: Shape): number {{\n  switch (s.kind) {{\n    case \"sq\": return s.s * s.s;\n    case \"rect\": return s.w * s.h;\n    case \"tri\": return (s.b * s.h) / 2;\n  }}\n}}\n\n"
            f"const list: Shape[] = [{{ kind: \"sq\", s: {a} }}, {{ kind: \"rect\", w: {a}, h: {b} }}, {{ kind: \"tri\", b: {2 * a}, h: {b} }}];\nconsole.log(list.map(area).join(\"+\"));")
    return out(code, why="Ümumi kind sahəsi ilə birlik tipi (discriminated union) switch-də avtomatik daralır.")


def a_utility(r):
    a = r.randint(18, 40)
    n = r.choice(NAMES)
    code = (f"interface User {{\n  name: string;\n  age: number;\n  city: string;\n}}\n\nconst base: User = {{ name: \"{n}\", age: {a}, city: \"Bakı\" }};\n"
            f"const patch: Partial<User> = {{ age: {a + 1} }};\nconst u: User = {{ ...base, ...patch }};\nconst short: Pick<User, \"name\" | \"age\"> = {{ name: u.name, age: u.age }};\n"
            f"console.log(Object.keys(short).length, u.age, u.city);")
    return out(code, why="Partial<T> bütün sahələri istəyə bağlı, Pick<T, K> isə yalnız seçilmiş sahələri saxlayır.")


def a_abstract(r):
    a, b = r.randint(2, 9), r.randint(2, 9)
    code = (f"abstract class Animal {{\n  constructor(protected name: string) {{}}\n  abstract sound(): string;\n  speak(): string {{\n    return `${{this.name}}:${{this.sound()}}`;\n  }}\n}}\n\n"
            f"class Dog extends Animal {{\n  sound() {{ return \"hav\"; }}\n}}\n\nclass Cat extends Animal {{\n  sound() {{ return \"miyav\"; }}\n  speak() {{ return super.speak().toUpperCase(); }}\n}}\n\n"
            f"const zoo: Animal[] = [new Dog(\"Rex\"), new Cat(\"Mır\")];\nconsole.log(zoo.map(z => z.speak()).join(\" \"));")
    return out(code)


def a_overload_narrow(r):
    v = r.choice(["null", "undefined", "0", '""', "5", '"abc"'])
    code = (f"function norm(v: string | number | null | undefined): string {{\n  if (v == null) return \"boş\";\n  if (typeof v === \"number\") return v === 0 ? \"sıfır\" : `n${{v}}`;\n  return v.length ? v.toUpperCase() : \"boş sətir\";\n}}\n\n"
            f"console.log(norm({v}));")
    return out(code, extra=["boş", "sıfır", "n5", "ABC", "boş sətir", "abc", "n0"], why="v == null həm null, həm undefined üçün doğrudur.")


def a_generic_constraint(r):
    ws = r.sample(WORDS, 3)
    code = (f"function longest<T extends {{ length: number }}>(a: T, b: T): T {{\n  return a.length >= b.length ? a : b;\n}}\n\n"
            f"console.log(longest(\"{ws[0]}\", \"{ws[1]}\"), longest([1, 2, 3], [4, 5]).length);")
    return out(code)


def a_async(r):
    a, b = r.randint(1, 9), r.randint(1, 9)
    code = (f"async function f(x: number): Promise<number> {{\n  return x * 2;\n}}\n\nasync function main(): Promise<void> {{\n  const [p, q] = await Promise.all([f({a}), f({b})]);\n  console.log(p + q);\n}}\n\nmain();")
    return out(code)


def a_order(r):
    code = "console.log(\"A\");\nsetTimeout(() => console.log(\"B\"), 0);\nPromise.resolve().then(() => console.log(\"C\"));\nqueueMicrotask(() => console.log(\"D\"));\nconsole.log(\"E\");"
    run = code
    return dict(kind="out", lang=L, code=code, run=run, muts=[], extra=["A E C D B", "A B C D E", "A E B C D", "A C D E B", "A E D C B"],
                ask="Proqram çap etdiyi sətirləri hansı ardıcıllıqla çıxaracaq? (sətirlər boşluqla ayrılıb)", join=" ")


def af_type(r):
    code = "function first<T>(arr: T[]): ___ {\n  return arr[0];\n}\n\nconst x = first([3, 1, 2]);\nconsole.log(x * 2);"
    return fill(code, ["T", "T[]", "string", "void", "never"], ask="Kodun xətasız (strict) kompilyasiya olunub «{out}» çap etməsi üçün ___ yerinə hansı tip yazılmalıdır?")


BEGIN_C = [("arith", b_arith), ("types", b_types), ("str", b_string), ("loop", b_loop), ("arr", b_array), ("enum", b_enum), ("func", b_func),
           ("ftype", bf_type), ("fop", bf_op)]
BEGIN_O = [("arith", b_arith), ("loop", b_loop), ("num", bo_num), ("while", bo_while), ("arr", b_array), ("func", b_func)]
MID_C = [("iface", m_interface), ("union", m_union), ("gen", m_generic), ("cls", m_class), ("tuple", m_tuple), ("rec", m_record),
         ("ro", m_readonly), ("fkw", mf_kw)]
MID_O = [("union", m_union), ("cls", m_class), ("tuple", m_tuple), ("rec", m_record), ("red", mo_reduce), ("ro", m_readonly)]
ADV_C = [("keyof", a_keyof), ("disc", a_discriminated), ("util", a_utility), ("abs", a_abstract), ("narrow", a_overload_narrow),
         ("gc", a_generic_constraint), ("order", a_order), ("ftype", af_type)]
ADV_O = [("keyof", a_keyof), ("disc", a_discriminated), ("util", a_utility), ("narrow", a_overload_narrow), ("async", a_async), ("gc", a_generic_constraint)]

K_BEGIN = mcqs([
    ("TypeScript nədir?", "JavaScript-in statik tipləşdirmə əlavə olunmuş üst dəsti", ["tamamilə yeni proqramlaşdırma dili, JavaScript-lə əlaqəsi yoxdur", "verilənlər bazası", "CSS önişlemcisi", "brauzer"]),
    ("TypeScript faylının uzantısı nədir?", ".ts", [".js", ".tsx yalnız", ".type", ".tjs"]),
    ("TypeScript kodunu JavaScript-ə çevirən kompilyator əmri hansıdır?", "tsc", ["tsx-run", "node", "npm build", "jsc"]),
    ("Massiv tipi necə yazılır?", "number[]", ["array<number>()", "[number]s", "numbers", "Array(number)"]),
    ("Dəyişənin istəyə bağlı (optional) xassəsi necə göstərilir?", "email?: string", ["email!: string", "?email: string", "email: string?", "optional email: string"]),
    ("Bir neçə tipdən biri ola bilən tip (union) necə yazılır?", "string | number", ["string & number", "string, number", "string or number", "<string, number>"]),
    ("any tipi nə deməkdir?", "tip yoxlaması söndürülür, istənilən dəyər ola bilər", ["yalnız ədəd", "yalnız obyekt", "heç bir dəyər ola bilməz", "null və undefined"]),
    ("Funksiyanın heç nə qaytarmadığını göstərən tip hansıdır?", "void", ["null", "never", "empty", "undefined[]"]),
])
K_MID = mcqs([
    ("interface ilə type alias arasındakı fərqlərdən biri hansıdır?", "interface eyni adla təkrar elan olunanda birləşir (declaration merging)", ["type obyekt tipini təsvir edə bilməz", "interface union tipi ola bilər", "fərq yoxdur", "type yalnız ədədlər üçündür"]),
    ("unknown tipi any-dən nə ilə fərqlənir?", "unknown dəyərdən istifadə etməzdən əvvəl tip yoxlaması tələb edir", ["fərq yoxdur", "unknown istənilən əməliyyata icazə verir", "unknown yalnız null ola bilər", "any daha təhlükəsizdir"]),
    ("Generic (ümumiləşdirilmiş) funksiya necə elan olunur?", "function f<T>(x: T): T", ["function f(x: T): T", "function<T> f(x)", "generic function f(x)", "function f(x: any<T>)"]),
    ("as açar sözü nə edir?", "tip təsdiqi (type assertion) — kompilyatora tipi bildirir", ["dəyəri icra zamanı çevirir", "dəyişən yaradır", "modulu idxal edir", "tipi silir"]),
    ("tsconfig.json-da strict: true nə edir?", "bir sıra ciddi tip yoxlamalarını (strictNullChecks və s.) aktivləşdirir", ["kodu kiçildir", "testləri işə salır", "JavaScript-i qadağan edir", "kompilyasiyanı sürətləndirir"]),
    ("private ilə #private sahələrin fərqi nədir?", "private yalnız kompilyasiya zamanı, #private isə icra zamanı da gizlidir", ["fərq yoxdur", "#private yalnız TypeScript-də var", "private icra zamanı gizlidir", "#private miras alınır"]),
    ("Non-null assertion operatoru (!) nə edir?", "kompilyatora dəyərin null/undefined olmadığını bildirir", ["dəyəri inkar edir", "dəyəri null edir", "icra zamanı yoxlama aparır", "dəyəri kopyalayır"]),
    ("enum-un alternativi kimi çox istifadə olunan konstruksiya hansıdır?", "sətir literal tiplərinin birliyi: \"a\" | \"b\"", ["namespace", "class", "any", "Symbol tipi"]),
])
K_ADV = mcqs([
    ("never tipi nəyi ifadə edir?", "heç vaxt baş verməyən dəyəri (məs. həmişə xəta atan funksiyanın nəticəsi)", ["null-u", "boş massivi", "istənilən dəyəri", "void-in sinonimini"]),
    ("Şərti tip (conditional type) necə yazılır?", "T extends string ? A : B", ["if T is string then A else B", "T ? A : B", "T == string ? A : B", "conditional<T, A, B>"]),
    ("infer açar sözü harada istifadə olunur?", "şərti tiplərdə tipi çıxarmaq üçün", ["dəyişən elanında", "funksiya çağırışında", "sinif konstruktorunda", "modul idxalında"]),
    ("Mapped type nümunəsi hansıdır?", "{ [K in keyof T]: T[K] | null }", ["T[] | null", "Array<keyof T>", "keyof T[]", "T extends K"]),
    ("satisfies operatoru (TS 4.9) nə edir?", "ifadənin tipə uyğunluğunu yoxlayır, amma çıxarılmış dar tipi saxlayır", ["tipi any-yə çevirir", "dəyəri icra zamanı yoxlayır", "tipi silir", "interfeys yaradır"]),
    ("declare açar sözü nə üçündür?", "başqa yerdə (məs. JavaScript-də) mövcud olan dəyişən və ya modulun tipini bildirmək üçün", ["dəyişən yaratmaq üçün", "funksiyanı çağırmaq üçün", "kodu kompilyasiya etmək üçün", "modulu silmək üçün"]),
    (".d.ts faylları nədir?", "yalnız tip elanlarını saxlayan fayllar", ["test faylları", "kompilyasiya olunmuş JavaScript", "konfiqurasiya faylları", "şablon faylları"]),
    ("Template literal type nümunəsi hansıdır?", "type Ev = `on${Capitalize<string>}`", ["type Ev = 'on' + string", "type Ev = string.concat('on')", "type Ev = `${on}`()", "type Ev = template<string>"]),
])
BEGIN_C += K_BEGIN
MID_C += K_MID
ADV_C += K_ADV
LEVELS = {"beginner": (BEGIN_C, BEGIN_O), "intermediate": (MID_C, MID_O), "advanced": (ADV_C, ADV_O)}
