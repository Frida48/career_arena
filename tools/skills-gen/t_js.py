"""JavaScript: kod şablonları (Node.js-də real icra) və bilik sualları."""
from skcore import Bad, mcqs

L = "js"
WORDS = ["javascript", "kitab", "dunya", "proqram", "alma", "brauzer", "kompyuter", "baki", "server", "telefon"]
NAMES = ["Ali", "Leyla", "Murad", "Aysel", "Kamran", "Nigar", "Elvin", "Sevda"]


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
    code = f"let a = {a};\nlet b = {b};\nconsole.log(a {op} b + {c});"
    muts = [f"console.log({a} {o} {b} + {c});" for o in ["%", "*", "-", "/"] if o != op] + [f"console.log({a} {op} ({b} + {c}));"]
    return out(code, muts)


def b_concat(r):
    a, b, c = r.randint(1, 9), r.randint(1, 9), r.randint(1, 9)
    k = r.randint(0, 3)
    if k == 0:
        code = f'console.log({a} + {b} + "{c}");'
    elif k == 1:
        code = f'console.log("{a}" + {b} + {c});'
    elif k == 2:
        code = f'console.log("{a}" - {b} + {c});'
    else:
        code = f'console.log("{a}" * "{b}" + "{c}");'
    extra = [str(a + b + c), f"{a}{b}{c}", f"{a + b}{c}", f"{a}{b + c}", str(a - b + c), f"{a * b}{c}", str(a * b + c), "NaN"]
    return out(code, extra=extra, why="«+» sətirlə rast gələndə birləşdirir; «-», «*» isə sətri ədədə çevirir.")


def b_equal(r):
    pairs = [('5 == "5"', '5 === "5"'), ('0 == false', '0 === false'), ('null == undefined', 'null === undefined'),
             ('"" == 0', '"" === 0'), ('1 == "1.0"', '1 === 1.0')]
    a, b = r.choice(pairs)
    code = f"console.log({a}, {b});"
    return out(code, extra=["true true", "false false", "true false", "false true", "true", "false"],
               why="== tipləri çevirib müqayisə edir, === isə tipləri də yoxlayır.")


def b_typeof(r):
    vals = ['42', '"42"', 'true', 'null', 'undefined', '[1, 2]', '{}', '3.5', 'NaN', 'function () {}']
    a, b = r.sample(vals, 2)
    code = f"console.log(typeof {a}, typeof {b});"
    pool = ["number", "string", "boolean", "object", "undefined", "function", "array", "null", "float", "NaN"]
    extra = [f"{x} {y}" for x in pool for y in pool]
    r.shuffle(extra)
    return out(code, extra=extra[:30], why="typeof null «object», typeof [] də «object» qaytarır.")


def b_str(r):
    w = r.choice(WORDS)
    k = r.randint(0, 3)
    i, j = sorted(r.sample(range(len(w)), 2))
    if k == 0:
        code = f'const s = "{w}";\nconsole.log(s.length, s[{i}]);'
        muts = [f'console.log({len(w) - 1}, "{w}"[{i}]);', f'console.log({len(w)}, "{w}"[{i + 1}]);', f'console.log({len(w) + 1}, "{w}"[{i - 1 if i else 1}]);']
    elif k == 1:
        code = f'const s = "{w}";\nconsole.log(s.slice({i}, {j}));'
        muts = [f'console.log("{w}".slice({i}, {j + 1}));', f'console.log("{w}".slice({i + 1}, {j}));', f'console.log("{w}".substr({i}, {j}));', f'console.log("{w}".slice({i}));']
    elif k == 2:
        code = f'const s = "{w}";\nconsole.log(s.toUpperCase().slice(-{j - i + 1}));'
        muts = [f'console.log("{w}".toUpperCase().slice(0, {j - i + 1}));', f'console.log("{w}".slice(-{j - i + 1}));', f'console.log("{w}".toUpperCase().slice(-{j - i}));']
    else:
        code = f'const s = "{w}";\nconsole.log(s.indexOf("{w[j]}"), s.includes("{w[i].upper()}"));'
        muts = [f'console.log({j}, true);', f'console.log("{w}".lastIndexOf("{w[j]}"), false);']
    return out(code, muts)


def b_loop(r):
    a, b, st = r.randint(0, 3), r.randint(6, 12), r.choice([1, 2, 3])
    code = f"let t = 0;\nfor (let i = {a}; i < {b}; i += {st}) {{\n  t += i;\n}}\nconsole.log(t);"
    muts = [f"let t = 0;\nfor (let i = {a}; i <= {b}; i += {st}) t += i;\nconsole.log(t);", f"let t = 0;\nfor (let i = {a + 1}; i < {b}; i += {st}) t += i;\nconsole.log(t);",
            f"let t = 0;\nfor (let i = {a}; i < {b}; i += {st}) t++;\nconsole.log(t);"]
    return out(code, muts)


def b_array(r):
    xs = r.sample(range(1, 30), 4)
    v = r.randint(30, 50)
    k = r.randint(0, 2)
    if k == 0:
        code = f"const a = {xs};\na.push({v});\na.shift();\nconsole.log(a.length, a[0]);"
        muts = [f"const a = {xs};\na.push({v});\nconsole.log(a.length, a[0]);", f"const a = {xs};\na.push({v});\na.pop();\nconsole.log(a.length, a[0]);"]
    elif k == 1:
        code = f"const a = {xs};\na.unshift({v});\nconsole.log(a.indexOf({xs[1]}), a.length);"
        muts = [f"console.log(1, 5);", f"console.log(2, 4);", f"console.log(1, 4);"]
    else:
        code = f"const a = {xs};\nconsole.log(a.slice(1, 3), a.length);"
        muts = [f"console.log({xs}.slice(1, 4), 4);", f"console.log({xs}.slice(0, 3), 4);", f"console.log({xs}.slice(1, 3), 2);"]
    return out(code, muts)


def b_if(r):
    x = r.randint(-5, 25)
    a, b = sorted(r.sample(range(0, 20), 2))
    code = (f'const x = {x};\nif (x > {b}) {{\n  console.log("A");\n}} else if (x > {a}) {{\n  console.log("B");\n}} else if (x === {a}) {{\n'
            f'  console.log("C");\n}} else {{\n  console.log("D");\n}}')
    return out(code, extra=["A", "B", "C", "D", "AB", "BC"])


def b_truthy(r):
    vals = ['0', '""', '"0"', '[]', 'null', '"false"', 'NaN', '-1', 'undefined', '{}']
    a, b, c = r.sample(vals, 3)
    code = f"console.log(Boolean({a}), !!{b}, !{c});"
    return out(code, extra=["true true true", "false false false", "true false true", "false true false", "true true false",
                            "false false true", "true false false", "false true true"],
               why="Yalançı (falsy) dəyərlər: false, 0, \"\", null, undefined, NaN. Qalanları, o cümlədən \"0\" və [] doğrudur (truthy).")


def b_ternary(r):
    a, b = r.randint(1, 20), r.randint(1, 20)
    code = f'const a = {a}, b = {b};\nconst m = a > b ? a - b : b - a;\nconsole.log(m % 2 === 0 ? "cüt" : "tək", m);'
    return out(code, extra=[f"cüt {abs(a - b)}", f"tək {abs(a - b)}", f"cüt {a - b}", f"tək {b - a}", f"tək {a + b}", f"cüt {a + b}"])


def bf_op(r):
    a, b = r.randint(10, 30), r.randint(3, 7)
    ops = ["+", "-", "*", "%", "**"]
    op = r.choice(ops)
    return fill(f"const a = {a}, b = {b};\nconsole.log(a ___ b);", [op] + [o for o in ops if o != op])


def bf_cmp(r):
    n = r.randint(4, 9)
    code = "let c = 0;\nfor (let i = 0; i ___ " + str(n) + "; i++) {\n  c++;\n}\nconsole.log(c);"
    cands = ["<", "<=", ">", ">=", "==="]
    return fill(code, cands)


def bo_num(r):
    a, b, c = r.randint(2, 9), r.randint(2, 9), r.randint(2, 5)
    return out(f"let x = {a};\nx += {b};\nx *= {c};\nx--;\nconsole.log(x);")


def bo_len(r):
    w = r.choice(WORDS)
    n = r.randint(2, 3)
    return out(f'const s = "{w}";\nconsole.log(s.repeat({n}).length);')


# ======================= ORTA =======================
def m_map_filter(r):
    xs = r.sample(range(1, 15), 6)
    m = r.choice([2, 3])
    code = f"const a = {xs};\nconst r = a.filter(x => x % {m} === 0).map(x => x * 2);\nconsole.log(r);"
    muts = [f"console.log({xs}.filter(x => x % {m} !== 0).map(x => x * 2));", f"console.log({xs}.map(x => x * 2).filter(x => x % {m} === 0));",
            f"console.log({xs}.filter(x => x % {m} === 0));"]
    return out(code, muts)


def m_reduce(r):
    xs = r.sample(range(1, 10), 5)
    init = r.choice([0, 1, 10])
    op = r.choice(["+", "*"])
    if op == "*" and init == 0:
        init = 1
    code = f"const a = {xs};\nconsole.log(a.reduce((acc, x) => acc {op} x, {init}));"
    muts = [f"console.log({xs}.reduce((acc, x) => acc {op} x));", f"console.log({xs}.slice(1).reduce((acc, x) => acc {op} x, {init}));"]
    return out(code, muts)


def m_sort(r):
    xs = r.sample([1, 2, 5, 10, 12, 21, 3, 100, 25, 9], 5)
    k = r.randint(0, 1)
    if k == 0:
        code = f"const a = {xs};\na.sort();\nconsole.log(a);"
        muts = [f"console.log({xs}.sort((x, y) => x - y));", f"console.log({xs}.sort((x, y) => y - x));", f"console.log({xs});"]
        why = "sort() funksiyasız çağırılanda elementləri sətir kimi (leksikoqrafik) sıralayır."
    else:
        code = f"const a = {xs};\na.sort((x, y) => y - x);\nconsole.log(a[0], a[a.length - 1]);"
        muts = [f"const a = {xs}.sort();\nconsole.log(a[0], a[a.length - 1]);", f"const a = {xs}.sort((x, y) => x - y);\nconsole.log(a[0], a[a.length - 1]);"]
        why = ""
    return out(code, muts, why=why)


def m_destructure(r):
    xs = r.sample(range(1, 20), 4)
    k = r.randint(0, 1)
    if k == 0:
        code = f"const [a, , b, ...rest] = {xs};\nconsole.log(a, b, rest.length);"
        muts = [f"console.log({xs[0]}, {xs[1]}, 2);", f"console.log({xs[0]}, {xs[2]}, 2);", f"console.log({xs[1]}, {xs[2]}, 1);"]
    else:
        n = r.choice(NAMES)
        code = f'const user = {{ name: "{n}", age: {xs[0]} }};\nconst {{ name, city = "Bakı", age: a }} = user;\nconsole.log(name, city, a);'
        muts = [f'console.log("{n}", undefined, {xs[0]});', f'console.log("{n}", "Bakı", undefined);']
    return out(code, muts)


def m_spread(r):
    a = r.sample(range(1, 9), 3)
    b = r.sample(range(1, 9), 2)
    code = f"const a = {a};\nconst b = [...a, ...{b}, ...a.slice(1)];\nconsole.log(b.length, Math.max(...b));"
    return out(code)


def m_obj(r):
    a, b = r.randint(1, 9), r.randint(1, 9)
    code = f"const o = {{ x: {a}, y: {b} }};\nconst p = {{ ...o, y: {a + b}, z: {a * b} }};\nconsole.log(Object.keys(p).length, p.y, o.y);"
    muts = [f"console.log(3, {b}, {b});", f"console.log(3, {a + b}, {a + b});", f"console.log(4, {a + b}, {b});"]
    return out(code, muts)


def m_nullish(r):
    vals = ["0", "null", '""', "undefined", "false", "5"]
    a, b = r.sample(vals, 2)
    code = f"const a = {a};\nconst b = {b};\nconsole.log(a ?? 7, b || 7);"
    return out(code, why="?? yalnız null/undefined üçün, || isə bütün yalançı dəyərlər üçün ikinci tərəfi qaytarır.")


def m_scope(r):
    n = r.randint(3, 5)
    k = r.randint(0, 1)
    if k == 0:
        code = f"const fs = [];\nfor (var i = 0; i < {n}; i++) {{\n  fs.push(() => i);\n}}\nconsole.log(fs.map(f => f()));"
        muts = [code.replace("var i", "let i")]
    else:
        code = f"const fs = [];\nfor (let i = 0; i < {n}; i++) {{\n  fs.push(() => i);\n}}\nconsole.log(fs.map(f => f()));"
        muts = [code.replace("let i", "var i")]
    return out(code, muts, why="var funksiya səviyyəli bir dəyişəndir; let isə hər iterasiya üçün yeni bağlama yaradır.")


def m_template(r):
    a, b = r.randint(2, 9), r.randint(2, 9)
    n = r.choice(NAMES)
    code = f'const n = "{n}", a = {a}, b = {b};\nconsole.log(`${{n}}: ${{a + b}}${{a}}`);'
    return out(code, extra=[f"{n}: {a + b + a}", f"{n}: {a}{b}{a}", f"n: {a + b}{a}", f"${{n}}: ${{a + b}}${{a}}", f"{n}: {a + b} {a}"])


def m_string_methods(r):
    s = r.choice(["a-b-c-d", "10,20,30,40", "one two  three", "x::y::z"])
    sep = {"a-b-c-d": "-", "10,20,30,40": ",", "one two  three": " ", "x::y::z": "::"}[s]
    code = f'const parts = "{s}".split("{sep}");\nconsole.log(parts.length, parts.join("|"));'
    return out(code)


def m_closure(r):
    a, k = r.randint(0, 5), r.randint(2, 4)
    code = (f"function counter(start) {{\n  let c = start;\n  return () => {{ c += {k}; return c; }};\n}}\n"
            f"const f = counter({a});\nconst g = counter({a});\nf(); f();\nconsole.log(f(), g());")
    muts = [f"console.log({a + 3 * k}, {a + 4 * k});", f"console.log({a + 2 * k}, {a + k});", f"console.log({a + 3 * k}, {a});"]
    return out(code, muts, why="Hər counter çağırışı öz ayrıca c dəyişənini yaradır.")


def m_hoist(r):
    a = r.randint(1, 9)
    code = f"console.log(typeof x, typeof f);\nvar x = {a};\nfunction f() {{ return x; }}"
    return out(code, extra=["number function", "undefined undefined", "number undefined", "undefined object", "object function"],
               why="var elanı yuxarı qaldırılır (dəyəri yox), funksiya elanı isə tam qaldırılır.")


def m_parse(r):
    s = r.choice(["42px", "3.75kg", "0x1A", "  17 ", "12abc34", "abc12"])
    code = f'console.log(parseInt("{s}"), Number("{s}"));'
    return out(code)


def mf_method(r):
    xs = r.sample(range(1, 20), 5)
    meths = ["map(x => x * 2)", "filter(x => x > 10)", "slice(1, 3)", "reverse()", "concat([0])"]
    m = r.choice(meths)
    return fill(f"const a = {xs};\nconsole.log(a.___);", [m] + [x for x in meths if x != m])


def mo_reduce(r):
    xs = r.sample(range(1, 10), 4)
    return out(f"const a = {xs};\nconsole.log(a.reduce((s, x, i) => s + x * i, 0));")


# ======================= İRƏLİ =======================
def a_this(r):
    a = r.randint(1, 9)
    code = (f"const o = {{\n  v: {a},\n  f() {{ return this.v; }},\n  g() {{ return [1, 2].map(x => x + this.v); }},\n}};\n"
            f"const h = o.f;\nconsole.log(o.f(), o.g(), typeof h);")
    return out(code, extra=[f"{a} [ {a + 1}, {a + 2} ] function", f"{a} [ NaN, NaN ] function", f"undefined [ {a + 1}, {a + 2} ] function",
                            f"{a} [ 1, 2 ] function", f"{a} [ {a + 1}, {a + 2} ] undefined"],
               why="Ox funksiyası öz this-ini yaratmır, əhatə edən metodun this-ini istifadə edir.")


def a_proto(r):
    a, b = r.randint(1, 9), r.randint(1, 9)
    code = (f"class A {{\n  constructor() {{ this.v = {a}; }}\n  get() {{ return this.v; }}\n}}\n"
            f"class B extends A {{\n  constructor() {{ super(); this.v += {b}; }}\n  get() {{ return super.get() * 2; }}\n}}\n"
            f"const x = new B();\nconsole.log(x.get(), x instanceof A);")
    return out(code, extra=[f"{a * 2} true", f"{a + b} true", f"{(a + b) * 2} false", f"{a + b * 2} true", f"{a * 2 + b} true"])


def a_static(r):
    a = r.randint(1, 5)
    code = (f"class C {{\n  static count = 0;\n  constructor() {{\n    C.count++;\n    this.id = C.count * {a};\n  }}\n}}\n"
            f"const x = new C(), y = new C();\nconsole.log(x.id, y.id, C.count);")
    return out(code)


def a_generator(r):
    n = r.randint(4, 7)
    code = (f"function* gen(n) {{\n  for (let i = 0; i < n; i++) {{\n    if (i % 2) yield i * i;\n  }}\n}}\n"
            f"const g = gen({n});\ng.next();\nconsole.log([...g]);")
    return out(code, why="next() ilk dəyəri istehlak edir.")


def a_recursion(r):
    n = r.randint(1000, 99999)
    k = r.randint(0, 1)
    if k == 0:
        code = f"function f(n) {{\n  return n === 0 ? 0 : (n % 10) + f(Math.floor(n / 10));\n}}\nconsole.log(f({n}));"
    else:
        w = r.choice(WORDS)
        code = f'function f(s) {{\n  return s.length <= 1 ? s : f(s.slice(1)) + s[0];\n}}\nconsole.log(f("{w}"));'
    return out(code)


def a_reference(r):
    xs = r.sample(range(1, 9), 3)
    code = f"const a = {xs};\nconst b = a;\nconst c = [...a];\nb.push(0);\nc.push(9);\nconsole.log(a.length, b.length, c.length, a === b, a === c);"
    return out(code)


def a_set_map(r):
    xs = [r.randint(1, 5) for _ in range(7)]
    code = f"const a = {xs};\nconst s = new Set(a);\nconst m = new Map();\nfor (const x of a) m.set(x, (m.get(x) || 0) + 1);\nconsole.log(s.size, Math.max(...m.values()));"
    return out(code)


def a_float(r):
    k = r.randint(0, 3)
    code = ["console.log(0.1 + 0.2 === 0.3, (0.1 + 0.2).toFixed(2));", "console.log(0.1 * 3, 0.3 === 0.1 * 3);",
            "console.log([1, 2, 3] + [4, 5]);", "console.log([] + {}, [] == false);"][k]
    return out(code)


def a_optional(r):
    a = r.randint(1, 9)
    code = f'const o = {{ a: {{ b: {a} }} }};\nconsole.log(o?.a?.b, o?.x?.b, o.x?.b ?? "yox");'
    return out(code)


def a_args(r):
    xs = r.sample(range(1, 9), r.randint(2, 4))
    code = f"function f(a, b = 10, ...rest) {{\n  return a + b + rest.length;\n}}\nconsole.log(f({', '.join(map(str, xs))}), f({xs[0]}), f.length);"
    return out(code, why="f.length yalnız defolt dəyəri olmayan, rest olmayan parametrləri sayır.")


def a_label(r):
    n = r.randint(3, 5)
    code = (f"let c = 0;\nouter: for (let i = 0; i < {n}; i++) {{\n  for (let j = 0; j < {n}; j++) {{\n    if (j === i) continue outer;\n"
            f"    if (i + j > {n}) break outer;\n    c++;\n  }}\n}}\nconsole.log(c);")
    return out(code)


def a_json(r):
    a = r.randint(1, 9)
    code = f'const o = {{ a: {a}, b: undefined, c: [1, null], d: () => 1 }};\nconsole.log(JSON.stringify(o));'
    return out(code, why="JSON.stringify undefined və funksiya dəyərli xassələri buraxır.")


def af_method(r):
    xs = r.sample(range(1, 20), 5)
    meths = ["some(x => x > 15)", "every(x => x > 0)", "find(x => x > 10)", "findIndex(x => x > 10)", "includes(7)"]
    m = r.choice(meths)
    return fill(f"const a = {xs};\nconsole.log(a.___);", [m] + [x for x in meths if x != m])


def ao_num(r):
    t = r.randint(2, 6)
    code = "function f(n) {\n  return n <= 1 ? 1 : n * f(n - 1);\n}\nconsole.log(f(___) % 7);"
    return fill(code, [str(t)] + [str(x) for x in range(0, 9) if x != t][:4], space=[str(x) for x in range(0, 12) if x != t],
                ask="Proqramın çıxışı «{out}» olması üçün ___ yerinə hansı tam ədəd yazılmalıdır?")


BEGIN_C = [("arith", b_arith), ("concat", b_concat), ("eq", b_equal), ("typeof", b_typeof), ("str", b_str), ("loop", b_loop),
           ("arr", b_array), ("if", b_if), ("truthy", b_truthy), ("tern", b_ternary), ("fop", bf_op), ("fcmp", bf_cmp)]
BEGIN_O = [("arith", b_arith), ("loop", b_loop), ("num", bo_num), ("len", bo_len), ("concat", b_concat), ("str", b_str)]
MID_C = [("mf", m_map_filter), ("red", m_reduce), ("sort", m_sort), ("des", m_destructure), ("spread", m_spread), ("obj", m_obj),
         ("null", m_nullish), ("scope", m_scope), ("tpl", m_template), ("sm", m_string_methods), ("clo", m_closure),
         ("hoist", m_hoist), ("parse", m_parse), ("fm", mf_method)]
MID_O = [("red", m_reduce), ("spread", m_spread), ("clo", m_closure), ("mo", mo_reduce), ("sm", m_string_methods), ("obj", m_obj)]
ADV_C = [("this", a_this), ("proto", a_proto), ("gen", a_generator), ("ref", a_reference), ("float", a_float), ("opt", a_optional),
         ("args", a_args), ("json", a_json), ("fm", af_method), ("scope", m_scope)]
ADV_O = [("static", a_static), ("rec", a_recursion), ("setmap", a_set_map), ("label", a_label), ("args", a_args), ("fnum", ao_num),
         ("gen", a_generator), ("clo", m_closure)]

K_BEGIN = mcqs([
    ("JavaScript-də dəyişməyən (yenidən təyin olunmayan) dəyişən hansı açar sözlə elan olunur?", "const", ["let", "var", "static", "final"]),
    ("Brauzer konsoluna məlumat çıxaran əmr hansıdır?", "console.log()", ["print()", "echo()", "System.out.println()", "write()"]),
    ("JavaScript-də tək sətirlik şərh necə yazılır?", "// şərh", ["# şərh", "<!-- şərh -->", "-- şərh", "/* şərh"]),
    ("Massivin elementlərinin sayını hansı xassə verir?", "length", ["size", "count", "len", "length()"]),
    ("typeof [] ifadəsinin nəticəsi nədir?", "\"object\"", ["\"array\"", "\"list\"", "\"undefined\"", "\"Array\""]),
    ("Hansı dəyər «yalançı» (falsy) deyil?", "\"0\"", ["0", "\"\"", "null", "NaN"]),
    ("Massivin sonundan elementi silən metod hansıdır?", "pop()", ["shift()", "push()", "remove()", "slice()"]),
    ("HTML səhifəsinə JavaScript faylı hansı teqlə qoşulur?", "<script src=\"app.js\"></script>", ["<js src=\"app.js\">", "<link src=\"app.js\">", "<code src=\"app.js\">", "<import src=\"app.js\">"]),
    ("Hansı operator həm dəyəri, həm də tipi müqayisə edir?", "===", ["==", "=", "!=", "=>"]),
    ("Funksiya hansı açar sözlə təyin olunur?", "function", ["def", "func", "fn", "method"]),
    ("Math.floor(4.7) nəyə bərabərdir?", "4", ["5", "4.7", "4.5", "-4"]),
    ("Elan olunmuş, lakin dəyər verilməmiş dəyişənin dəyəri nədir?", "undefined", ["null", "0", "\"\"", "NaN"]),
    ("Sətri tam ədədə çevirən funksiya hansıdır?", "parseInt()", ["toInt()", "Integer()", "int()", "parseNumber()"]),
    ("Hansı dövr ən azı bir dəfə mütləq işləyir?", "do...while", ["while", "for", "for...of", "for...in"]),
    ("Sətrin bütün hərflərini böyük edən metod hansıdır?", "toUpperCase()", ["upper()", "toUpper()", "capitalize()", "bigCase()"]),
    ("NaN === NaN ifadəsinin qiyməti nədir?", "false", ["true", "NaN", "undefined", "xəta verir"]),
    ("Hansı açar söz dövrün cari iterasiyasını buraxıb növbətiyə keçir?", "continue", ["break", "skip", "next", "return"]),
])
K_MID = mcqs([
    ("let və var arasındakı əsas fərq nədir?", "let blok səviyyəli, var funksiya səviyyəli görünmə sahəsinə malikdir", ["fərq yoxdur", "let yalnız ədədlər üçündür", "var sabit dəyişən yaradır", "let qlobal obyektə xassə əlavə edir"]),
    ("Ox funksiyasının (arrow function) adi funksiyadan fərqi hansıdır?", "öz this dəyərini yaratmır", ["return yaza bilməz", "parametr qəbul etmir", "yalnız bir dəfə çağırıla bilər", "hoisting ilə tam qaldırılır"]),
    ("Array.prototype.map metodu nə qaytarır?", "yeni massiv", ["ilkin massivi dəyişib onu", "undefined", "bir ədəd", "boolean"]),
    ("forEach metodu nə qaytarır?", "undefined", ["yeni massiv", "elementlərin sayını", "true", "ilkin massivi"]),
    ("Obyekti JSON sətrinə çevirən funksiya hansıdır?", "JSON.stringify()", ["JSON.parse()", "JSON.toString()", "Object.json()", "JSON.encode()"]),
    ("Promise-in üç vəziyyəti hansılardır?", "pending, fulfilled, rejected", ["start, run, stop", "open, closed, error", "waiting, done, failed", "new, active, finished"]),
    ("Spread operatoru necə yazılır?", "...", ["**", "=>", "&&", "::"]),
    ("Obyektin bütün açarlarını massiv kimi qaytaran metod hansıdır?", "Object.keys()", ["Object.values()", "Object.entries()", "Object.items()", "Object.getKeys()"]),
    ("setTimeout(fn, 0) funksiyanı nə vaxt işə salır?", "cari kod və mikro tapşırıqlar bitdikdən sonra", ["dərhal, növbəti sətirdən əvvəl", "heç vaxt", "0 millisaniyədə, kodun icrasını dayandıraraq", "yalnız səhifə yenilənəndə"]),
    ("Hansı metod massivdə şərtə uyğun ilk elementi qaytarır?", "find()", ["filter()", "some()", "indexOf()", "every()"]),
    ("Template literal (şablon sətri) hansı simvolla yazılır?", "` (backtick)", ["' (tək dırnaq)", "\" (cüt dırnaq)", "# simvolu", "$ simvolu"]),
    ("try...catch blokunda xətadan asılı olmayaraq həmişə işləyən blok hansıdır?", "finally", ["else", "always", "default", "end"]),
    ("Hansı ifadə massiv olub-olmadığını düzgün yoxlayır?", "Array.isArray(x)", ["typeof x === \"array\"", "x instanceof Object", "x.isArray()", "typeof x === \"object\""]),
    ("Obyekti dəyişməz (yeni xassə əlavə olunmayan, mövcudlar dəyişməyən) edən metod hansıdır?", "Object.freeze()", ["Object.seal()", "Object.lock()", "Object.const()", "Object.final()"]),
])
K_ADV = mcqs([
    ("Bu kod hansı ardıcıllıqla çap edir?", "1 4 3 2", ["1 2 3 4", "1 3 4 2", "1 4 2 3", "4 1 3 2"],
     "console.log(1);\nsetTimeout(() => console.log(2), 0);\nPromise.resolve().then(() => console.log(3));\nconsole.log(4);"),
    ("async funksiya həmişə nə qaytarır?", "Promise", ["undefined", "qaytardığı dəyərin özünü", "generator", "callback"]),
    ("await açar sözü harada istifadə oluna bilər?", "async funksiyanın içində (və ya modulun yuxarı səviyyəsində)", ["istənilən funksiyada", "yalnız dövrlərdə", "yalnız sinif konstruktorunda", "yalnız setTimeout içində"]),
    ("Promise.all([...]) massivdəki promise-lərdən biri rədd edilərsə nə baş verir?", "qaytarılan promise dərhal rədd edilir", ["xəta nəzərə alınmır", "qalan nəticələr qaytarılır", "proqram dayanır", "yalnız uğurlu nəticələr qaytarılır"]),
    ("JavaScript-də obyektlər arasında varislik hansı mexanizmlə həyata keçirilir?", "prototiplər", ["interfeyslər", "şablonlar", "makrolar", "modullar"]),
    ("Event loop-da Promise callback-ləri hansı növbəyə düşür?", "mikro tapşırıqlar (microtask) növbəsinə", ["makro tapşırıqlar növbəsinə", "render növbəsinə", "heç bir növbəyə", "yaddaş yığınına (heap)"]),
    ("Closure (qapanma) nədir?", "funksiyanın yarandığı mühitin dəyişənlərinə sonradan da çıxışı", ["funksiyanın özünü çağırması", "obyektin dondurulması", "modulu bağlamaq", "dəyişəni silmək"]),
    ("WeakMap-in Map-dən əsas fərqi nədir?", "açarları yalnız obyekt ola bilər və zəif saxlanılır", ["daha sürətlidir", "açarları yalnız sətir olur", "sıralanmış saxlanılır", "dəyərləri dəyişdirilə bilməz"]),
    ("fn.call(obj, a, b) və fn.apply(obj, [a, b]) arasındakı fərq nədir?", "arqumentlərin ötürülmə formasında", ["call this-i dəyişmir", "apply funksiyanı qaytarır, çağırmır", "fərq yoxdur, ikisi də bind kimidir", "call yalnız ox funksiyaları üçündür"]),
    ("fn.bind(obj) nə qaytarır?", "this-i obj-ə bağlanmış yeni funksiya", ["funksiyanın nəticəsini", "obj-i", "undefined", "Promise"]),
    ("Symbol tipinin əsas xüsusiyyəti nədir?", "hər yaradılan Symbol unikaldır", ["ədədləri saxlayır", "sətrin qısa formasıdır", "yalnız massivlərdə işləyir", "JSON-a avtomatik daxil olur"]),
    ("\"use strict\" rejimində elan olunmamış dəyişənə dəyər mənimsətmək nəyə səbəb olur?", "ReferenceError", ["qlobal dəyişən yaranır", "undefined qaytarılır", "xəbərdarlıq çap olunur", "heç nə"]),
])
BEGIN_C += K_BEGIN
MID_C += K_MID
ADV_C += K_ADV
LEVELS = {"beginner": (BEGIN_C, BEGIN_O), "intermediate": (MID_C, MID_O), "advanced": (ADV_C, ADV_O)}


def a2_flat(r):
    xs = [r.sample(range(1, 10), r.randint(1, 3)) for _ in range(3)]
    k = r.randint(0, 1)
    if k == 0:
        code = f"const a = {xs};\nconst f = a.flat();\nconsole.log(f.length, f.reduce((s, x) => s + x, 0));"
    else:
        code = f"const a = {xs};\nconst f = a.flatMap(x => x.length > 1 ? x.slice(0, 2) : []);\nconsole.log(f.length, Math.max(...f, 0));"
    return out(code)


def a2_chars(r):
    w = r.choice(["javascript", "brauzer", "programlasdirma", "algoritm", "funksiya", "massivler"])
    code = f'const s = "{w}";\nconst c = [...s].reduce((m, ch) => (m[ch] = (m[ch] || 0) + 1, m), {{}});\nconsole.log(Object.keys(c).length, Math.max(...Object.values(c)));'
    return out(code)


def a2_sortobj(r):
    names = r.sample(NAMES, 4)
    ages = [r.randint(18, 40) for _ in range(4)]
    objs = ", ".join(f'{{ n: "{n}", a: {a} }}' for n, a in zip(names, ages))
    code = f"const p = [{objs}];\np.sort((x, y) => y.a - x.a || x.n.localeCompare(y.n));\nconsole.log(p[0].n, p[3].a);"
    return out(code)


# ======================= 2-ci dəst: əlavə bilik sualları =======================
K2_BEGIN = mcqs([
    ("Bloka aid, sonradan dəyəri dəyişdirilə bilən dəyişən hansı açar sözlə elan olunur?", "let", ["const", "def", "dim", "val"]),
    ("Massivin əvvəlinə element əlavə edən metod hansıdır?", "unshift()", ["shift()", "push()", "prepend()", "insert()"]),
    ("\"5\" * 2 ifadəsinin nəticəsi nədir?", "10", ["\"55\"", "\"52\"", "NaN", "xəta verir"]),
    ("Math.round(2.5) nəyə bərabərdir?", "3", ["2", "2.5", "2.0", "NaN"]),
    ("JavaScript-də sətrin uzunluğunu hansı xassə verir?", "length", ["size", "count", "len()", "length()"]),
    ("«və» məntiqi operatoru JavaScript-də necə yazılır?", "&&", ["and", "&", "AND", "||"]),
    ("Hansı ifadə istifadəçiyə xəbərdarlıq pəncərəsi göstərir?", "alert(\"Salam\")", ["console.log(\"Salam\")", "print(\"Salam\")", "msg(\"Salam\")", "window.print(\"Salam\")"]),
    ("typeof \"salam\" ifadəsinin nəticəsi nədir?", "\"string\"", ["\"text\"", "\"char\"", "\"object\"", "\"String\""]),
    ("Massivin elementlərini bir sətrə birləşdirən metod hansıdır?", "join()", ["concat()", "merge()", "toList()", "combine()"]),
    ("10 % 4 ifadəsinin nəticəsi nədir?", "2", ["2.5", "0", "4", "1"]),
], tid="k2")
K2_MID = mcqs([
    ("Obyektin bütün dəyərlərini massiv kimi qaytaran metod hansıdır?", "Object.values()", ["Object.keys()", "Object.entries()", "Object.items()", "Object.data()"]),
    ("JSON sətrini obyektə çevirən funksiya hansıdır?", "JSON.parse()", ["JSON.stringify()", "JSON.toObject()", "Object.fromJSON()", "JSON.decode()"]),
    ("Massivdə ən azı bir elementin şərti ödəyib-ödəmədiyini yoxlayan metod hansıdır?", "some()", ["every()", "find()", "filter()", "includes()"]),
    ("Funksiyanın standart (defolt) parametri necə yazılır?", "function f(x = 5) {}", ["function f(x := 5) {}", "function f(x == 5) {}", "function f(default x = 5) {}", "function f(x ?= 5) {}"]),
    ("DOM-da id-yə görə element tapan metod hansıdır?", "document.getElementById(\"id\")", ["document.getElement(\"#id\")", "document.findById(\"id\")", "document.queryId(\"id\")", "window.getElementById(\"id\")"]),
    ("Elementə klik hadisəsi əlavə etmək üçün hansı metod istifadə olunur?", "addEventListener(\"click\", f)", ["onEvent(\"click\", f)", "attachClick(f)", "addClick(f)", "listen(\"click\", f)"]),
    ("Massivin bir hissəsini ilkin massivi dəyişmədən qaytaran metod hansıdır?", "slice()", ["splice()", "cut()", "substr()", "pop()"]),
    ("Ədədi müəyyən sayda onluq rəqəmlə sətrə çevirən metod hansıdır?", "toFixed()", ["toPrecisionInt()", "round()", "toDecimal()", "format()"]),
    ("Rest parametri necə yazılır?", "function f(...args) {}", ["function f(*args) {}", "function f(args...) {}", "function f(&args) {}", "function f([args]) {}"]),
    ("localStorage-də saxlanan məlumat nə vaxt silinir?", "açıq şəkildə silinənə qədər qalır", ["brauzer tabı bağlananda", "səhifə yenilənəndə", "24 saatdan sonra", "sessiya bitəndə"]),
], tid="k2")
K2_ADV = mcqs([
    ("Promise.allSettled() nə qaytarır?", "bütün promise-lər bitəndən sonra hər birinin nəticəsini (uğurlu və ya rədd) təsvir edən massiv", ["yalnız ilk bitən promise-in nəticəsini", "ilk rədd edilən promise-in xətasını", "yalnız uğurlu nəticələri", "heç nə"]),
    ("Promise.race() nə qaytarır?", "ilk həll olunan (uğurlu və ya rədd) promise-in nəticəsini", ["bütün nəticələri", "ən uzun çəkən promise-in nəticəsini", "yalnız uğurlu nəticələri", "undefined"]),
    ("Debounce texnikasının məqsədi nədir?", "funksiyanın tez-tez təkrarlanan hadisələrdə yalnız son hadisədən müəyyən vaxt sonra işləməsini təmin etmək", ["funksiyanı paralel işlətmək", "funksiyanın nəticəsini keşləmək", "hadisələri ləğv etmək", "funksiyanı dərhal iki dəfə işlətmək"]),
    ("ES modullarında idxal necə yazılır?", "import { f } from \"./mod.js\";", ["require(\"./mod.js\").f;", "include \"./mod.js\";", "using f from \"./mod.js\";", "#import \"./mod.js\""]),
    ("Proxy obyekti nə üçün istifadə olunur?", "obyekt üzərindəki əməliyyatları (oxuma, yazma və s.) ələ keçirib dəyişmək üçün", ["şəbəkə sorğusu göndərmək üçün", "obyektin dərin surətini çıxarmaq üçün", "obyekti dondurmaq üçün", "modulu yükləmək üçün"]),
    ("structuredClone(obj) nə edir?", "obyektin dərin surətini çıxarır", ["obyektin dayaz surətini çıxarır", "obyekti JSON sətrinə çevirir", "obyekti dondurur", "obyekti silir"]),
    ("Generator funksiya necə elan olunur?", "function* gen() {}", ["function gen*() {}", "generator gen() {}", "async gen() {}", "function gen() yield {}"]),
    ("Tagged template literal nədir?", "şablon sətrinin funksiya ilə emal olunması: tag`mətn ${x}`", ["HTML teqi daxil olan sətir", "yalnız oxuna bilən sətir", "şərh kimi yazılan sətir", "JSON sətri"]),
], tid="k2")
LEVELS2 = {"beginner": (BEGIN_C + K2_BEGIN, BEGIN_O), "intermediate": (MID_C + K2_MID, MID_O),
           "advanced": (ADV_C + [("flat", a2_flat), ("so", a2_sortobj)] + K2_ADV, ADV_O + [("flat", a2_flat), ("ch", a2_chars), ("so", a2_sortobj)])}
