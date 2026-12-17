"""C++: kod şablonları (g++ -std=c++17 ilə real icra) və bilik sualları.
Qeyri-müəyyən davranış (UB) yaradan konstruksiyalardan qaçılır: işarəli daşma, eyni ifadədə bir neçə yan təsir və s."""
from skcore import Bad, mcqs

L = "cpp"
WORDS = ["cpp", "kitab", "dunya", "proqram", "alma", "istanbul", "kompyuter", "baki", "server", "telefon"]


def prog(body, pre="", inc=("iostream",)):
    body = "\n".join("    " + l if l else "" for l in body.strip("\n").split("\n"))
    head = "".join(f"#include <{i}>\n" for i in inc) + "using namespace std;\n\n"
    return head + (pre.strip("\n") + "\n\n" if pre else "") + f"int main() {{\n{body}\n    return 0;\n}}"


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
    code = prog(f"int a = {a}, b = {b};\ncout << a {op} b + {c} << endl;")
    muts = [prog(f"cout << {a} {o} {b} + {c} << endl;") for o in ["/", "%", "*", "-"] if o != op] + [prog(f"cout << {a} {op} ({b} + {c}) << endl;")]
    return out(code, muts, why="int / int tam bölmədir.")


def b_double(r):
    a, b = r.randint(7, 30), r.choice([2, 4, 5, 8])
    code = prog(f"int a = {a};\ndouble x = a / {b};\ndouble y = a / {b}.0;\ncout << x << \" \" << y << endl;")
    muts = [prog(f'cout << {a}.0 / {b} << " " << {a}.0 / {b} << endl;'), prog(f'cout << {a // b} << " " << {a // b} << endl;'),
            prog(f'cout << {a // b + 1} << " " << {a}.0 / {b} << endl;')]
    return out(code, muts, why="a / 2 tam bölünür, sonra double-a mənimsədilir.")


def b_incr(r):
    a = r.randint(1, 9)
    k = r.randint(0, 2)
    body = [f"int x = {a};\nint y = x++;\nint z = ++x;\ncout << x << \" \" << y << \" \" << z << endl;",
            f"int x = {a};\nint y = x--;\ny += 2;\ncout << x << \" \" << y << endl;",
            f"int x = {a}, y = {a};\nint p = x++ * 2;\nint q = ++y * 2;\ncout << p << \" \" << q << endl;"][k]
    return out(prog(body))


def b_string(r):
    w = r.choice(WORDS)
    i = r.randrange(len(w) - 2)
    n = r.randint(2, len(w) - i)
    k = r.randint(0, 2)
    if k == 0:
        code = prog(f'string s = "{w}";\ncout << s.substr({i}, {n}) << endl;', inc=("iostream", "string"))
        muts = [prog(f'string s = "{w}";\ncout << s.substr({i}, {n + 1}) << endl;'), prog(f'string s = "{w}";\ncout << s.substr({i + 1}, {n}) << endl;'),
                prog(f'string s = "{w}";\ncout << s.substr({i}, {max(1, n - 1)}) << endl;'), prog(f'string s = "{w}";\ncout << s.substr({i}) << endl;')]
        why = "substr(pos, n) pos mövqeyindən başlayaraq n simvol götürür."
    elif k == 1:
        code = prog(f'string s = "{w}";\ncout << s.size() << " " << s[{i}] << endl;', inc=("iostream", "string"))
        muts = [prog(f'string s = "{w}";\ncout << s.size() - 1 << " " << s[{i}] << endl;'), prog(f'string s = "{w}";\ncout << s.size() << " " << s[{i + 1}] << endl;')]
        why = ""
    else:
        code = prog(f'string s = "{w}";\ns += "{w[:2]}";\ncout << s.find("{w[i]}") << " " << s.length() << endl;', inc=("iostream", "string"))
        muts = []
        why = "find ilk rast gəlinən mövqeyi qaytarır."
    return out(code, muts, why=why)


def b_loop(r):
    a, b, st = r.randint(0, 3), r.randint(6, 12), r.choice([1, 2, 3])
    code = prog(f"int t = 0;\nfor (int i = {a}; i < {b}; i += {st}) {{\n    t += i;\n}}\ncout << t << endl;")
    muts = [prog(f"int t = 0;\nfor (int i = {a}; i <= {b}; i += {st}) t += i;\ncout << t << endl;"), prog(f"int t = 0;\nfor (int i = {a + 1}; i < {b}; i += {st}) t += i;\ncout << t << endl;"),
            prog(f"int t = 0;\nfor (int i = {a}; i < {b}; i += {st}) t++;\ncout << t << endl;")]
    return out(code, muts)


def b_char(r):
    ch = r.choice("abcdefghk")
    k = r.randint(1, 5)
    code = prog(f"char c = '{ch}';\nc = c + {k};\nint n = c - 'a';\ncout << c << \" \" << n << endl;")
    return out(code, why="char əslində ədəddir (ASCII kodu); hərfə ədəd əlavə etmək növbəti hərfləri verir.")


def b_cast(r):
    v = r.choice([3.99, 7.5, -2.7, 9.01, 12.49])
    import math
    code = prog(f"double d = {v};\nint n = (int)d;\ncout << n << \" \" << n * 2 << endl;")
    extra = [f"{round(v)} {round(v) * 2}", f"{math.floor(v)} {math.floor(v) * 2}", f"{math.ceil(v)} {math.ceil(v) * 2}", f"{v} {v * 2}"]
    return out(code, extra=extra, why="(int) çevrilməsi kəsr hissəni sıfıra doğru atır.")


def b_if(r):
    x = r.randint(-5, 25)
    a, b = sorted(r.sample(range(0, 20), 2))
    code = prog(f'int x = {x};\nif (x > {b})\n    cout << "A";\nelse if (x > {a})\n    cout << "B";\nelse if (x == {a})\n    cout << "C";\nelse\n    cout << "D";\ncout << endl;')
    return out(code, extra=["A", "B", "C", "D", "AB", "BC"])


def b_switch(r):
    v = r.randint(1, 4)
    code = prog(f'int v = {v};\nswitch (v) {{\n    case 1: cout << "a";\n    case 2: cout << "b"; break;\n    case 3: cout << "c";\n    default: cout << "d";\n}}\ncout << endl;')
    return out(code, extra=["a", "b", "c", "d", "ab", "cd", "abcd", "bcd"], why="break olmayan case-dən sonra icra növbəti case-ə keçir.")


def b_array(r):
    xs = r.sample(range(1, 30), 5)
    i, j = r.randint(0, 4), r.randint(0, 4)
    code = prog(f"int a[5] = {{{', '.join(map(str, xs))}}};\ncout << a[{i}] + a[{j}] << endl;")
    return out(code)


def b_bool(r):
    a, b = r.randint(0, 9), r.randint(0, 9)
    code = prog(f"int a = {a}, b = {b};\ncout << (a > b) << \" \" << (a == b || b > 5) << \" \" << !(a < 3) << endl;")
    return out(code, why="cout bool-u defolt olaraq 1 və ya 0 kimi çap edir.")


def bf_op(r):
    a, b = r.randint(10, 30), r.randint(3, 7)
    ops = ["+", "-", "*", "/", "%"]
    op = r.choice(ops)
    return fill(prog(f"int a = {a}, b = {b};\ncout << (a ___ b) << endl;"), [op] + [o for o in ops if o != op])


def bf_cmp(r):
    n = r.randint(4, 9)
    return fill(prog(f"int c = 0;\nfor (int i = 0; i ___ {n}; i++)\n    c++;\ncout << c << endl;"), ["<", "<=", ">", ">=", "=="])


def bo_num(r):
    a, b, c = r.randint(2, 9), r.randint(2, 9), r.randint(2, 5)
    return out(prog(f"int x = {a};\nx += {b};\nx *= {c};\nx %= 7;\ncout << x << endl;"))


def bo_while(r):
    n = r.randint(20, 90)
    d = r.choice([2, 3])
    return out(prog(f"int n = {n}, k = 0;\nwhile (n > 0) {{\n    n /= {d};\n    k++;\n}}\ncout << k << endl;"))


# ======================= ORTA =======================
def m_ref(r):
    a, b = r.randint(1, 9), r.randint(1, 9)
    pre = "void f(int x, int& y) {\n    x += 10;\n    y += 10;\n}"
    code = prog(f"int a = {a}, b = {b};\nf(a, b);\ncout << a << \" \" << b << endl;", pre)
    extra = [f"{a + 10} {b + 10}", f"{a + 10} {b}", f"{a} {b}", f"{b} {a + 10}"]
    return out(code, extra=extra, why="Dəyərlə ötürülən parametr surətdir; istinadla (&) ötürülən isə əsl dəyişəndir.")


def m_pointer(r):
    xs = r.sample(range(1, 30), 5)
    i = r.randint(0, 2)
    k = r.randint(1, 2)
    code = prog(f"int a[5] = {{{', '.join(map(str, xs))}}};\nint* p = a + {i};\n*p = *p + {k};\np += {k};\ncout << *p << \" \" << a[{i}] << endl;")
    return out(code, why="p + k göstəricini k element irəli aparır; *p göstərilən elementi verir.")


def m_vector(r):
    xs = r.sample(range(1, 30), 4)
    v = r.randint(30, 60)
    code = prog(f"vector<int> a = {{{', '.join(map(str, xs))}}};\na.push_back({v});\na.erase(a.begin() + 1);\na.insert(a.begin(), {v + 1});\ncout << a.size() << \" \" << a[1] << \" \" << a.back() << endl;",
                inc=("iostream", "vector"))
    return out(code)


def m_sort(r):
    xs = r.sample(range(1, 40), 6)
    k = r.randint(0, 1)
    if k == 0:
        code = prog(f"vector<int> a = {{{', '.join(map(str, xs))}}};\nsort(a.begin(), a.end(), greater<int>());\ncout << a[0] << \" \" << a[2] << endl;",
                    inc=("iostream", "vector", "algorithm"))
    else:
        code = prog(f"vector<int> a = {{{', '.join(map(str, xs))}}};\nsort(a.begin() + 1, a.end() - 1);\ncout << a[1] << \" \" << a[4] << endl;",
                    inc=("iostream", "vector", "algorithm"))
    return out(code)


def m_map(r):
    w = r.choice(["banana", "mississippi", "abracadabra", "programming", "kakadu"])
    code = prog(f'map<char, int> m;\nfor (char c : string("{w}"))\n    m[c]++;\ncout << m.size() << " " << m.begin()->first << " " << m.rbegin()->second << endl;',
                inc=("iostream", "map", "string"))
    return out(code, why="std::map açarları artan sırada saxlayır.")


def m_set(r):
    xs = [r.randint(1, 9) for _ in range(7)]
    code = prog(f"set<int> s = {{{', '.join(map(str, xs))}}};\ncout << s.size() << \" \" << *s.begin() << \" \" << *s.rbegin() << endl;", inc=("iostream", "set"))
    return out(code)


def m_class(r):
    a, b = r.randint(1, 9), r.randint(1, 9)
    pre = (f"class Counter {{\n    int v;\npublic:\n    Counter(int s) : v(s) {{}}\n    void add(int k) {{ v += k; }}\n    int get() const {{ return v; }}\n}};")
    code = prog(f"Counter c({a});\nCounter d = c;\nc.add({b});\nd.add(1);\ncout << c.get() << \" \" << d.get() << endl;", pre)
    return out(code, extra=[f"{a + b} {a + b + 1}", f"{a + b} {a}", f"{a + b + 1} {a + b + 1}", f"{a} {a + 1}"],
               why="Counter d = c; surət yaradır, obyektlər müstəqildir.")


def m_overload(r):
    a = r.randint(1, 9)
    pre = 'string f(int) { return "int"; }\nstring f(double) { return "double"; }\nstring f(char) { return "char"; }\nstring f(const string&) { return "string"; }'
    args = r.sample([f"{a}", f"{a}.5", f"'{chr(97 + a)}'", f'string("{a}")', f"{a} + 0.0", f"'a' + {a}"], 3)
    code = prog(f'cout << f({args[0]}) << " " << f({args[1]}) << " " << f({args[2]}) << endl;', pre, inc=("iostream", "string"))
    return out(code, why="'a' + 1 ifadəsinin tipi int-dir (char int-ə yüksəldilir).")


def m_nested(r):
    n = r.randint(3, 5)
    return out(prog(f"int c = 0;\nfor (int i = 0; i < {n}; i++)\n    for (int j = i; j < {n}; j++)\n        c += j - i;\ncout << c << endl;"))


def m_static_local(r):
    k = r.randint(2, 4)
    pre = "int next() {\n    static int c = 0;\n    c++;\n    return c * c;\n}"
    code = prog("int s = 0;\nfor (int i = 0; i < " + str(k) + "; i++)\n    s += next();\ncout << s << \" \" << next() << endl;", pre)
    return out(code, why="static lokal dəyişən çağırışlar arasında dəyərini saxlayır.")


def mf_method(r):
    w = r.choice(["programming", "abcdefgh", "algorithm", "computer"])
    i = r.randint(1, 3)
    meths = [f"substr({i}, 3)", f"substr({i})", "length()", f"at({i})", "front()"]
    m = r.choice(meths)
    return fill(prog(f'string s = "{w}";\ncout << s.___ << endl;', inc=("iostream", "string")), [m] + [x for x in meths if x != m])


def mo_ref(r):
    xs = r.sample(range(1, 9), 4)
    return out(prog(f"vector<int> a = {{{', '.join(map(str, xs))}}};\nfor (int& x : a) x *= 2;\nfor (int x : a) x += 100;\nint s = 0;\nfor (int x : a) s += x;\ncout << s << endl;",
                    inc=("iostream", "vector")), why="İstinadsız dövr dəyişəni surətdir, dəyişikliyi vektora təsir etmir.")


# ======================= İRƏLİ =======================
def a_virtual(r):
    pre = ('class A {\npublic:\n    virtual string f() { return "A"; }\n    string g() { return "a"; }\n    virtual ~A() {}\n};\n\n'
           'class B : public A {\npublic:\n    string f() override { return "B"; }\n    string g() { return "b"; }\n};')
    k = r.randint(0, 2)
    body = ['B b;\nA* p = &b;\ncout << p->f() << p->g() << endl;', 'B b;\nA& x = b;\ncout << x.f() << x.g() << b.g() << endl;',
            'B b;\nA a = b;\ncout << a.f() << a.g() << endl;'][k]
    return out(prog(body, pre, inc=("iostream", "string")), extra=["Aa", "Bb", "Ba", "Ab", "BaB", "Bab", "BBb", "AaA"],
               why="virtual metod obyektin real tipinə görə, qeyri-virtual metod isə göstəricinin/istinadın tipinə görə seçilir; obyekt dəyərlə kopyalananda «kəsilir» (slicing).")


def a_ctor_dtor(r):
    pre = ('struct T {\n    char n;\n    T(char c) : n(c) { cout << n; }\n    ~T() { cout << (char)(n - 32); }\n};')
    k = r.randint(0, 2)
    body = ['T a(\'a\');\n{\n    T b(\'b\');\n}\nT c(\'c\');', 'T a(\'a\'), b(\'b\');\nT* p = new T(\'p\');\ndelete p;',
            'for (int i = 0; i < 2; i++) {\n    T t(\'x\' + i);\n}\nT z(\'z\');'][k]
    return out(prog(body, pre), why="Destruktorlar obyekt görünmə sahəsindən çıxanda, yaradılmanın tərs sırası ilə çağırılır.")


def a_inherit_order(r):
    pre = ('struct A {\n    A() { cout << "A"; }\n    ~A() { cout << "~A"; }\n};\n\nstruct M {\n    M() { cout << "M"; }\n    ~M() { cout << "~M"; }\n};\n\n'
           'struct B : A {\n    M m;\n    B() { cout << "B"; }\n    ~B() { cout << "~B"; }\n};')
    return out(prog("{\n    B b;\n}\ncout << endl;", pre), extra=["ABM~B~M~A", "AMB~A~M~B", "MAB~B~A~M", "AMB~B~A~M", "ABM~M~B~A"],
               why="Əvvəl baza sinif, sonra üzv obyektlər, sonra sinfin öz konstruktoru; destruktorlar tərs sırada.")


def a_static_member(r):
    a = r.randint(1, 5)
    pre = f"struct C {{\n    static int count;\n    int id;\n    C() {{ count++; id = count * {a}; }}\n}};\nint C::count = 0;"
    return out(prog("C x, y, z;\ncout << x.id + z.id << \" \" << C::count << endl;", pre))


def a_template(r):
    a, b = r.randint(1, 9), r.randint(1, 9)
    pre = "template <typename T>\nT mx(T a, T b) {\n    return a > b ? a : b;\n}"
    code = prog(f'cout << mx({a}, {b}) << " " << mx(string("{r.choice(WORDS)}"), string("{r.choice(WORDS)}")) << " " << mx(2.5, 2.25) << endl;',
                pre, inc=("iostream", "string"))
    return out(code)


def a_recursion(r):
    k = r.randint(0, 1)
    if k == 0:
        n = r.randint(1000, 99999)
        code = prog(f"cout << f({n}) << endl;", "int f(int n) {\n    return n == 0 ? 0 : n % 10 + f(n / 10);\n}")
    else:
        m = r.randint(5, 9)
        code = prog(f"cout << f({m}) << endl;", "int f(int n) {\n    if (n <= 1) return n;\n    return f(n - 1) + f(n - 2);\n}")
    return out(code)


def a_unsigned(r):
    a = r.randint(1, 5)
    code = prog(f"unsigned int x = {a};\nx -= {a + 1};\ncout << (x > 1000) << \" \" << x % 10 << endl;")
    return out(code, why="unsigned tipdə sıfırdan aşağı düşmək 2^32 modulu ilə daşır (bu, müəyyən davranışdır).")


def a_lambda(r):
    a, b = r.randint(1, 9), r.randint(1, 9)
    code = prog(f"int x = {a};\nauto byVal = [x]() {{ return x * 2; }};\nauto byRef = [&x]() {{ return x * 2; }};\nx = {b};\ncout << byVal() << \" \" << byRef() << endl;")
    return out(code, extra=[f"{a * 2} {a * 2}", f"{b * 2} {b * 2}", f"{b * 2} {a * 2}", f"{a} {b}"],
               why="[x] lambdanın yarandığı andakı surəti, [&x] isə dəyişənin özünü tutur.")


def a_smartptr(r):
    pre = 'struct R {\n    R() { cout << "+"; }\n    ~R() { cout << "-"; }\n};'
    k = r.randint(0, 1)
    body = ['shared_ptr<R> a = make_shared<R>();\n{\n    shared_ptr<R> b = a;\n    cout << a.use_count();\n}\ncout << a.use_count();\na.reset();\ncout << "!" << endl;',
            'unique_ptr<R> a(new R());\nunique_ptr<R> b = move(a);\ncout << (a == nullptr) << (b != nullptr);\nb.reset();\ncout << "!" << endl;'][k]
    return out(prog(body, pre, inc=("iostream", "memory")))


def a_accumulate(r):
    xs = r.sample(range(1, 10), 5)
    code = prog(f"vector<int> a = {{{', '.join(map(str, xs))}}};\nint s = accumulate(a.begin(), a.end(), 0);\nint c = count_if(a.begin(), a.end(), [](int x) {{ return x % 2 == 0; }});\n"
                f"auto it = max_element(a.begin(), a.end());\ncout << s << \" \" << c << \" \" << (it - a.begin()) << endl;", inc=("iostream", "vector", "numeric", "algorithm"))
    return out(code)


def a_bits(r):
    a, b = r.randint(5, 60), r.randint(1, 15)
    op = r.choice(["&", "|", "^", "<<", ">>"])
    if op in ("<<", ">>"):
        b = r.randint(1, 3)
    return out(prog(f"cout << ({a} {op} {b}) << endl;"))


def af_num(r):
    t = r.randint(2, 6)
    code = prog("cout << f(___) % 7 << endl;", "int f(int n) {\n    return n <= 1 ? 1 : n * f(n - 1);\n}")
    return fill(code, [str(t)] + [str(x) for x in range(0, 9) if x != t][:4], space=[str(x) for x in range(0, 12) if x != t],
                ask="Proqramın çıxışı «{out}» olması üçün ___ yerinə hansı tam ədəd yazılmalıdır?")


def af_kw(r):
    pre = ('class A {\npublic:\n    ___ string name() { return "A"; }\n    virtual ~A() {}\n};\n\nclass B : public A {\npublic:\n    string name() { return "B"; }\n};')
    return fill(prog("A* p = new B();\ncout << p->name() << endl;\ndelete p;", pre, inc=("iostream", "string")), ["virtual", "static", "const", "inline", "explicit"],
                ask="Proqramın çıxışı «{out}» olması üçün ___ yerinə hansı açar söz yazılmalıdır?")


BEGIN_C = [("arith", b_arith), ("double", b_double), ("incr", b_incr), ("str", b_string), ("loop", b_loop), ("char", b_char),
           ("cast", b_cast), ("if", b_if), ("switch", b_switch), ("bool", b_bool), ("fop", bf_op), ("fcmp", bf_cmp)]
BEGIN_O = [("arith", b_arith), ("loop", b_loop), ("num", bo_num), ("while", bo_while), ("arr", b_array), ("incr", b_incr)]
MID_C = [("ref", m_ref), ("ptr", m_pointer), ("vec", m_vector), ("sort", m_sort), ("map", m_map), ("set", m_set), ("cls", m_class),
         ("ovl", m_overload), ("sl", m_static_local), ("fm", mf_method)]
MID_O = [("ptr", m_pointer), ("vec", m_vector), ("map", m_map), ("nest", m_nested), ("sl", m_static_local), ("ref", mo_ref)]
ADV_C = [("virt", a_virtual), ("cd", a_ctor_dtor), ("ord", a_inherit_order), ("lam", a_lambda), ("uns", a_unsigned), ("tpl", a_template),
         ("smart", a_smartptr), ("fkw", af_kw), ("acc", a_accumulate), ("rec", a_recursion), ("bits", a_bits)]
ADV_O = [("sm", a_static_member), ("rec", a_recursion), ("acc", a_accumulate), ("bits", a_bits), ("fnum", af_num), ("cd", a_ctor_dtor),
         ("smart", a_smartptr), ("uns", a_unsigned)]

K_BEGIN = mcqs([
    ("C++ proqramının icrası hansı funksiyadan başlayır?", "main()", ["start()", "init()", "run()", "begin()"]),
    ("Ekrana çıxış üçün hansı obyekt istifadə olunur?", "cout", ["cin", "print", "printf_obj", "console"]),
    ("cin hansı başlıq faylında elan olunub?", "<iostream>", ["<stdio>", "<input>", "<string>", "<cin>"]),
    ("Hansı operator cout ilə çıxışda istifadə olunur?", "<<", [">>", "->", "::", "<="]),
    ("Sətrin sonuna keçid və buferin boşaldılması üçün hansı manipulyator istifadə olunur?", "endl", ["newline", "\\t", "end", "flushln"]),
    ("Tək simvol saxlamaq üçün hansı tip istifadə olunur?", "char", ["string", "chr", "symbol", "letter"]),
    ("C++-da sabit dəyişən hansı açar sözlə elan olunur?", "const", ["final", "let", "static", "fixed"]),
    ("Hansı tip həqiqi (kəsr) ədəd saxlayır?", "double", ["int", "long", "char", "bool"]),
    ("Massivin ilk elementinin indeksi neçədir?", "0", ["1", "-1", "massivin ölçüsünə bərabər", "istənilən"]),
    ("«::» operatoru necə adlanır?", "görünmə sahəsi (scope resolution) operatoru", ["istinad operatoru", "göstərici operatoru", "müqayisə operatoru", "mənimsətmə operatoru"]),
    ("C++-da hansı dövr şərti sonda yoxlayır?", "do-while", ["while", "for", "range-based for", "switch"]),
    ("using namespace std; sətri nə edir?", "std adlar fəzasındakı adları std:: yazmadan istifadəyə imkan verir", ["standart kitabxananı yükləyir", "proqramı sürətləndirir", "bütün başlıq fayllarını qoşur", "main funksiyasını elan edir"]),
    ("bool tipinin mümkün dəyərləri hansılardır?", "true və false", ["0 və 1 sətirləri", "yes və no", "T və F", "on və off"]),
    ("Şərh (comment) hansı formada yazılır?", "// və ya /* */", ["# və ya ##", "<!-- -->", "-- və ya ;;", "' və ya REM"]),
])
K_MID = mcqs([
    ("Göstəricinin (pointer) işarə etdiyi dəyəri almaq üçün hansı operator istifadə olunur?", "*", ["&", "->", "::", "%"]),
    ("Dəyişənin ünvanını almaq üçün hansı operator istifadə olunur?", "&", ["*", "#", "@", "$"]),
    ("new ilə ayrılan yaddaş necə azad edilməlidir?", "delete ilə", ["free ilə avtomatik", "heç nə etmək lazım deyil", "remove ilə", "clear ilə"]),
    ("Sinifdə üzvlərin defolt giriş səviyyəsi nədir?", "private", ["public", "protected", "internal", "friend"]),
    ("struct-da üzvlərin defolt giriş səviyyəsi nədir?", "public", ["private", "protected", "internal", "static"]),
    ("std::vector-un ölçüsünü hansı metod qaytarır?", "size()", ["length", "count()", "capacity()", "len()"]),
    ("İstinad (reference) haqqında hansı doğrudur?", "elan olunanda mütləq başlanğıc dəyər almalıdır", ["sonradan başqa dəyişənə yönləndirilə bilər", "nullptr ola bilər", "ünvan arifmetikası dəstəkləyir", "yalnız massivlər üçündür"]),
    ("Konstruktorun xüsusiyyəti hansıdır?", "adı sinfin adı ilə eynidir və qaytarma tipi yoxdur", ["həmişə void qaytarır", "yalnız bir konstruktor ola bilər", "əl ilə çağırılmalıdır", "static olmalıdır"]),
    ("std::map elementləri hansı sırada saxlayır?", "açarlara görə artan sırada", ["əlavə olunma sırasında", "təsadüfi sırada", "dəyərlərə görə", "azalan sırada"]),
    ("std::unordered_map-in std::map-dən əsas fərqi nədir?", "elementləri hash cədvəlində sırasız saxlayır", ["təkrarlanan açarlara icazə verir", "yalnız tam ədəd açar qəbul edir", "daha az yaddaş tələb edən massivdir", "açarları azalan sırada saxlayır"]),
    ("Funksiyanın parametri const string& kimi verilməsinin üstünlüyü nədir?", "surət çıxarılmır və funksiya sətri dəyişə bilmir", ["sətir avtomatik böyük hərfə çevrilir", "funksiya daha az parametr alır", "sətir qlobal olur", "yaddaş sızması baş verir"]),
])
K_ADV = mcqs([
    ("Polimorf baza sinifdə destruktor niyə virtual olmalıdır?", "baza göstəricisi ilə silinəndə törəmə sinfin destruktorunun da çağırılması üçün", ["sürəti artırmaq üçün", "kompilyasiya xətasını aradan qaldırmaq üçün", "obyektin kopyalanmasını qadağan etmək üçün", "virtual olmaması mümkün deyil"]),
    ("RAII prinsipinin mahiyyəti nədir?", "resursun ömrünü obyektin ömrünə bağlamaq", ["bütün yaddaşı əl ilə idarə etmək", "istisnalardan istifadə etməmək", "qlobal dəyişənlərdən istifadə etmək", "hər sinfi virtual etmək"]),
    ("std::move nə edir?", "obyekti rvalue-ya çevirərək resurslarının köçürülməsinə imkan verir", ["obyekti yaddaşda başqa ünvana fiziki köçürür", "obyekti silir", "obyektin dərin surətini çıxarır", "göstəricini sıfırlayır"]),
    ("unique_ptr-i kopyalamaq mümkündürmü?", "xeyr, yalnız köçürmək (move) olar", ["bəli, istənilən qədər", "bəli, amma yalnız bir dəfə", "yalnız const olduqda", "yalnız massivlər üçün"]),
    ("Saf virtual funksiya necə elan olunur?", "virtual void f() = 0;", ["virtual void f() {};", "abstract void f();", "pure void f();", "void f() = virtual;"]),
    ("«Rule of three» hansı üç üzvə aiddir?", "destruktor, surət konstruktoru, surət mənimsətmə operatoru", ["konstruktor, destruktor, main", "new, delete, malloc", "public, private, protected", "move, copy, swap"]),
    ("Şablonlar (templates) nə vaxt konkret koda çevrilir?", "kompilyasiya zamanı", ["icra zamanı", "linklənmə bitəndən sonra icrada", "heç vaxt", "proqram yükləndikdə"]),
    ("Hansı halda qeyri-müəyyən davranış (undefined behavior) baş verir?", "işarəli int-in daşması (overflow)", ["unsigned int-in sıfırdan aşağı düşməsi", "boş vektorun size() çağırılması", "nullptr ilə müqayisə", "const dəyişənin oxunması"]),
    ("Göstərici (pointer) ilə istinad (reference) arasındakı fərq hansıdır?", "göstərici nullptr ola və başqa obyektə yönəldilə bilər, istinad isə yox", ["fərq yoxdur", "istinad yaddaşda ünvan saxlamır, göstərici saxlamır", "göstərici yalnız sinif obyektləri üçündür", "istinad həmişə heap-də yaranır"]),
    ("override açar sözünün faydası nədir?", "metod həqiqətən baza virtual metodu əvəz etmirsə, kompilyator xəta verir", ["metodu virtual edir", "metodu statik edir", "metodun sürətini artırır", "baza metodunu silir"]),
])
BEGIN_C += K_BEGIN
MID_C += K_MID
ADV_C += K_ADV
LEVELS = {"beginner": (BEGIN_C, BEGIN_O), "intermediate": (MID_C, MID_O), "advanced": (ADV_C, ADV_O)}


# ======================= 2-ci dəst =======================
def a2_stack_queue(r):
    vals = r.sample(range(1, 20), 5)
    k = r.randint(0, 1)
    if k == 0:
        body = "stack<int> s;\n" + "".join(f"s.push({v});\n" for v in vals) + "s.pop();\nint t = s.top();\ns.pop();\ncout << t + s.top() << \" \" << s.size() << endl;"
        inc = ("iostream", "stack")
    else:
        body = "queue<int> q;\n" + "".join(f"q.push({v});\n" for v in vals) + "q.pop();\nint t = q.front();\nq.pop();\ncout << t + q.front() << \" \" << q.back() << endl;"
        inc = ("iostream", "queue")
    return out(prog(body, inc=inc), why="stack LIFO (son daxil olan ilk çıxır), queue FIFO (ilk daxil olan ilk çıxır) prinsipi ilə işləyir.")


def a2_string_ops(r):
    w = r.choice(WORDS)
    k = r.randint(0, 1)
    if k == 0:
        body = f'string s = "{w}";\nreverse(s.begin(), s.end());\ns.erase(0, 2);\ncout << s << " " << s.size() << endl;'
    else:
        body = f'string s = "{w}";\nint c = count(s.begin(), s.end(), \'{r.choice(sorted(set(w)))}\');\ns.replace(0, 1, "XY");\ncout << s << " " << c << endl;'
    return out(prog(body, inc=("iostream", "string", "algorithm")))


def m2_bits_loop(r):
    n = r.randint(5, 200)
    return out(prog(f"int n = {n}, c = 0;\nwhile (n) {{\n    c += n & 1;\n    n >>= 1;\n}}\ncout << c << endl;"), why="Dövr ədədin ikilik yazılışındakı 1-lərin sayını hesablayır.")


K2_BEGIN = mcqs([
    ("Klaviaturadan məlumat oxumaq üçün hansı obyekt istifadə olunur?", "cin", ["cout", "input", "scanf_obj", "read"]),
    ("cin ilə oxuyarkən hansı operator istifadə olunur?", ">>", ["<<", "->", "::", "=>"]),
    ("int a = 7 % 3; ifadəsindən sonra a nəyə bərabərdir?", "1", ["2", "0", "3", "2.33"]),
    ("Hansı operator «bərabərdir» müqayisəsidir?", "==", ["=", "===", ":=", "eq"]),
    ("Dövrü dərhal dayandıran açar söz hansıdır?", "break", ["continue", "exit", "stop", "return_loop"]),
    ("Funksiya heç nə qaytarmırsa, qaytarma tipi nə yazılır?", "void", ["null", "empty", "none", "int"]),
    ("std::string sinfi hansı başlıq faylında elan olunub?", "<string>", ["<str>", "<cstring.h>", "<text>", "<iostream.h>"]),
    ("sizeof(char) neçədir?", "1", ["2", "4", "8", "0"]),
    ("Hansı ifadə x-i 1 artırır?", "x++", ["x+", "++x++", "x =+ 1", "x =+= 1"]),
    ("Massivin elementlərini sadalayan dövr necə yazılır (C++11)?", "for (int x : a)", ["for (x in a)", "foreach (int x in a)", "for each x of a", "for (int x = a)"]),
], tid="k2")
K2_MID = mcqs([
    ("Funksiyanın standart (defolt) arqumenti harada göstərilir?", "funksiya elanında parametrə = dəyər yazmaqla", ["funksiyanın gövdəsində", "main funksiyasında", "#define ilə", "çağırışda"]),
    ("inline funksiyanın məqsədi nədir?", "kompilyatora çağırış yerinə funksiyanın kodunu qoymağı təklif etmək", ["funksiyanı virtual etmək", "funksiyanı statik etmək", "funksiyanı ayrıca thread-də işlətmək", "funksiyanı gizlətmək"]),
    ("friend funksiya nəyə çıxış əldə edir?", "sinfin private və protected üzvlərinə", ["yalnız public üzvlərə", "yalnız statik üzvlərə", "bütün siniflərin üzvlərinə", "heç nəyə"]),
    ("std::vector-un sonundan elementi silən metod hansıdır?", "pop_back()", ["pop()", "remove_back()", "erase_last()", "pop_front()"]),
    ("Kopyalama konstruktoru hansı imzaya malikdir?", "T(const T& other)", ["T(T other)", "T(T* other)", "void T(const T&)", "T& T()"]),
    ("Operatorun yüklənməsi (operator overloading) nədir?", "operatorların istifadəçi tiplər üçün yenidən təyin olunması", ["yeni operatorların icad edilməsi", "operatorların silinməsi", "operatorların prioritetinin dəyişdirilməsi", "makroların istifadəsi"]),
    ("nullptr nədir?", "heç bir obyektə işarə etməyən göstərici dəyəri", ["0 tam ədədi", "boş sətir", "silinmiş obyekt", "xəta kodu"]),
    ("std::pair<int, string> p; p.second nəyə müraciət edir?", "string tipli ikinci elementə", ["int tipli birinci elementə", "cütün ölçüsünə", "növbəti cütə", "heç nəyə"]),
    ("Statik sinif üzvü haqqında hansı doğrudur?", "sinfin bütün obyektləri üçün bir nüsxədir", ["hər obyektin öz nüsxəsi var", "yalnız konstruktorda istifadə olunur", "dəyişdirilə bilməz", "yalnız private ola bilər"]),
    ("auto açar sözü nə edir?", "dəyişənin tipini başlanğıc dəyərdən kompilyatorun çıxarmasını təmin edir", ["dəyişəni avtomatik silir", "dəyişəni qlobal edir", "dəyişəni sabit edir", "yaddaşı avtomatik ayırır"]),
], tid="k2")
K2_ADV = mcqs([
    ("constexpr ilə elan olunan funksiya haqqında hansı doğrudur?", "şərait uyğun olduqda kompilyasiya zamanı hesablana bilər", ["həmişə icra zamanı hesablanır", "virtual olmalıdır", "heç nə qaytara bilməz", "yalnız makro ola bilər"]),
    ("std::shared_ptr obyekti nə vaxt silir?", "ona işarə edən son shared_ptr məhv olanda", ["ilk shared_ptr məhv olanda", "proqram bitəndə", "heç vaxt", "reset çağırılmadan dərhal"]),
    ("std::weak_ptr nə üçün istifadə olunur?", "shared_ptr-lər arasında dövri istinadların qarşısını almaq üçün", ["obyekti dərhal silmək üçün", "massiv saxlamaq üçün", "thread yaratmaq üçün", "göstəricini sabit etmək üçün"]),
    ("Move konstruktorunun imzası hansıdır?", "T(T&& other)", ["T(const T& other)", "T(T* other)", "T(move T other)", "T(&T other)"]),
    ("noexcept nəyi bildirir?", "funksiyanın istisna atmayacağını", ["funksiyanın heç nə qaytarmadığını", "funksiyanın virtual olduğunu", "funksiyanın sürətli olduğunu", "funksiyanın inline olduğunu"]),
    ("Şablonun ixtisaslaşdırılması (template specialization) nədir?", "müəyyən tip üçün şablonun ayrıca reallaşdırılması", ["şablonun silinməsi", "şablonun icra zamanı yaradılması", "şablonun makroya çevrilməsi", "şablonun virtual edilməsi"]),
    ("std::unique_lock və std::mutex nə üçün birlikdə istifadə olunur?", "thread-lər arasında paylaşılan məlumata girişi sinxronlaşdırmaq üçün", ["faylları kilidləmək üçün", "yaddaşı azad etmək üçün", "istisnaları tutmaq üçün", "göstəriciləri müqayisə etmək üçün"]),
    ("Virtual funksiyalar cədvəli (vtable) nə üçündür?", "icra zamanı virtual funksiyanın düzgün versiyasının seçilməsi üçün", ["statik üzvlərin saxlanması üçün", "şablonların yaradılması üçün", "yaddaşın idarə edilməsi üçün", "istisnaların ötürülməsi üçün"]),
], tid="k2")
LEVELS2 = {"beginner": (BEGIN_C + K2_BEGIN, BEGIN_O),
           "intermediate": (MID_C + [("bits", m2_bits_loop)] + K2_MID, MID_O + [("bits", m2_bits_loop)]),
           "advanced": (ADV_C + [("sq", a2_stack_queue), ("str", a2_string_ops)] + K2_ADV, ADV_O + [("sq", a2_stack_queue), ("str", a2_string_ops)])}
