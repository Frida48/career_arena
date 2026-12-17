"""C#: hər kod şablonu iki formada yazılır — göstərilən C# kodu və eyni semantikalı Java «əkiz»i.
Cavab Java əkizini javac + java ilə real icra edərək alınır. C#-a xas semantika (struct surəti, ref/out, new ilə gizlətmə,
LINQ və s.) əkizdə açıq şəkildə modelləşdirilir. Çapda bool və tam qiymətli double istifadə olunmur
(C# «True»/«3», Java «true»/«3.0» çap edir)."""
from skcore import Bad, mcqs

L = "cs"
WORDS = ["csharp", "kitab", "dunya", "proqram", "alma", "istanbul", "kompyuter", "baki", "server", "telefon"]


def _ind(s, n):
    return "\n".join((" " * n + l) if l else "" for l in s.strip("\n").split("\n"))


def cs(body, members="", pre="", using=("System",)):
    head = "".join(f"using {u};\n" for u in using) + "\n"
    mem = _ind(members, 4) + "\n\n" if members else ""
    return head + (pre.strip("\n") + "\n\n" if pre else "") + f"class Program\n{{\n{mem}    static void Main()\n    {{\n{_ind(body, 8)}\n    }}\n}}"


def jv(body, members="", pre="", imports=""):
    mem = _ind(members, 4) + "\n" if members else ""
    return (imports + "\n" if imports else "") + (pre.strip("\n") + "\n" if pre else "") + \
        f"public class Main {{\n{mem}    public static void main(String[] args) {{\n{_ind(body, 8)}\n    }}\n}}"


def out(code, run, muts=(), extra=(), why="", ask=None):
    d = dict(kind="out", lang=L, runlang="java", code=code, run=run, muts=list(muts), extra=list(extra), why=why)
    if ask:
        d["ask"] = ask
    return d


def fill(code, run, cands, space=(), why="", ask=None):
    d = dict(kind="fill", lang=L, runlang="java", code=code, run=run, cands=list(cands), space=list(space), why=why)
    if ask:
        d["ask"] = ask
    return d


W = "Console.WriteLine"
P = "System.out.println"


# ======================= BAŞLANĞIC =======================
def b_arith(r):
    a, b, c = r.randint(7, 40), r.randint(2, 9), r.randint(1, 9)
    op = r.choice(["/", "%", "*"])
    code = cs(f"int a = {a};\nint b = {b};\n{W}(a {op} b + {c});")
    run = jv(f"int a = {a};\nint b = {b};\n{P}(a {op} b + {c});")
    muts = [jv(f"{P}({a} {o} {b} + {c});") for o in ["/", "%", "*", "-"] if o != op] + [jv(f"{P}({a} {op} ({b} + {c}));")]
    return out(code, run, muts, why="int / int tam bölmədir, kəsr hissə atılır.")


def b_concat(r):
    a, b = r.randint(1, 9), r.randint(1, 9)
    k = r.randint(0, 2)
    e = [f'"S" + {a} + {b}', f'{a} + {b} + "S"', f'"S" + ({a} + {b})'][k]
    return out(cs(f"{W}({e});"), jv(f"{P}({e});"), extra=[f"S{a}{b}", f"S{a + b}", f"{a + b}S", f"{a}{b}S", f"S {a + b}", f"{a}{b}"],
               why="«+» soldan sağa hesablanır; sətirlə rastlaşandan sonra birləşdirmə aparılır.")


def b_interp(r):
    a, b = r.randint(2, 9), r.randint(2, 9)
    n = r.choice(["Ali", "Leyla", "Murad", "Aysel"])
    code = cs(f'string name = "{n}";\nint a = {a}, b = {b};\n{W}($"{{name}}: {{a * b}}-{{a + b}}");')
    run = jv(f'String name = "{n}";\nint a = {a}, b = {b};\n{P}(name + ": " + (a * b) + "-" + (a + b));')
    return out(code, run, extra=[f"{n}: {a}*{b}-{a}+{b}", f"{{name}}: {{a * b}}-{{a + b}}", f"{n}: {a * b}{a + b}", f"name: {a * b}-{a + b}", f"{n}: {a + b}-{a * b}"],
               why="$\"...\" sətir interpolyasiyasıdır: {} içindəki ifadələr hesablanıb yerinə qoyulur.")


def b_incr(r):
    a = r.randint(1, 9)
    k = r.randint(0, 1)
    body = [f"int x = {a};\nint y = x++;\nint z = ++x;\n{{W}}(x + \" \" + y + \" \" + z);", f"int x = {a};\nint y = x--;\ny += x;\n{{W}}(x + \" \" + y);"][k]
    return out(cs(body.replace("{W}", W)), jv(body.replace("{W}", P)))


def b_string(r):
    w = r.choice(WORDS)
    i = r.randrange(len(w) - 2)
    n = r.randint(2, len(w) - i)
    k = r.randint(0, 2)
    if k == 0:
        code = cs(f'string s = "{w}";\n{W}(s.Substring({i}, {n}));')
        run = jv(f'String s = "{w}";\n{P}(s.substring({i}, {i + n}));')
        muts = [jv(f'{P}("{w}".substring({i}, {i + n - 1}));'), jv(f'{P}("{w}".substring({i + 1}, {min(len(w), i + n + 1)}));'), jv(f'{P}("{w}".substring({i}));'),
                jv(f'{P}("{w}".substring({i}, {n}));') if n > i else jv(f'{P}("{w}".substring({i + 1}));')]
        why = "Substring(start, length) — start mövqeyindən başlayaraq length sayda simvol."
    elif k == 1:
        code = cs(f'string s = "{w}";\n{W}(s.Length + " " + s[{i}]);')
        run = jv(f'String s = "{w}";\n{P}(s.length() + " " + s.charAt({i}));')
        muts = [jv(f'{P}({len(w) - 1} + " " + "{w}".charAt({i}));'), jv(f'{P}({len(w)} + " " + "{w}".charAt({i + 1}));')]
        why = ""
    else:
        code = cs(f"string s = \"{w}\";\n{W}(s.IndexOf('{w[i]}') + s.Length);")
        run = jv(f"String s = \"{w}\";\n{P}(s.indexOf('{w[i]}') + s.length());")
        muts = []
        why = ""
    return out(code, run, muts, why=why)


def b_loop(r):
    a, b, st = r.randint(0, 3), r.randint(6, 12), r.choice([1, 2, 3])
    body = f"int t = 0;\nfor (int i = {a}; i < {b}; i += {st})\n{{\n    t += i;\n}}\n{{W}}(t);"
    muts = [jv(f"int t = 0;\nfor (int i = {a}; i <= {b}; i += {st}) t += i;\n{P}(t);"), jv(f"int t = 0;\nfor (int i = {a + 1}; i < {b}; i += {st}) t += i;\n{P}(t);"),
            jv(f"int t = 0;\nfor (int i = {a}; i < {b}; i += {st}) t++;\n{P}(t);")]
    return out(cs(body.replace("{W}", W)), jv(body.replace("{W}", P)), muts)


def b_cast(r):
    v = r.choice([3.99, 7.5, -2.7, 9.01, 12.49])
    import math
    code = cs(f"double d = {v};\nint n = (int)d;\n{W}(n * 10 + 1);")
    run = jv(f"double d = {v};\nint n = (int)d;\n{P}(n * 10 + 1);")
    extra = [str(round(v) * 10 + 1), str(math.floor(v) * 10 + 1), str(math.ceil(v) * 10 + 1)]
    return out(code, run, extra=extra, why="(int) çevrilməsi kəsr hissəni sıfıra doğru atır.")


def b_char(r):
    ch = r.choice("abcdefghk")
    k = r.randint(1, 5)
    code = cs(f"char c = '{ch}';\nc = (char)(c + {k});\nint n = c - 'a';\n{W}(c + \" \" + n);")
    run = jv(f"char c = '{ch}';\nc = (char)(c + {k});\nint n = c - 'a';\n{P}(c + \" \" + n);")
    return out(code, run)


def b_if(r):
    x = r.randint(-5, 25)
    a, b = sorted(r.sample(range(0, 20), 2))
    body = f'int x = {x};\nif (x > {b})\n    {{W}}("A");\nelse if (x > {a})\n    {{W}}("B");\nelse if (x == {a})\n    {{W}}("C");\nelse\n    {{W}}("D");'
    return out(cs(body.replace("{W}", W)), jv(body.replace("{W}", P)), extra=["A", "B", "C", "D", "AB", "BC"])


def b_switch(r):
    v = r.randint(1, 5)
    code = cs(f'int v = {v};\nstring s;\nswitch (v)\n{{\n    case 1:\n    case 2:\n        s = "kiçik";\n        break;\n    case 3:\n        s = "orta";\n        break;\n    default:\n        s = "böyük";\n        break;\n}}\n{W}(s);')
    run = jv(f'int v = {v};\nString s;\nswitch (v) {{\n    case 1:\n    case 2:\n        s = "kiçik";\n        break;\n    case 3:\n        s = "orta";\n        break;\n    default:\n        s = "böyük";\n        break;\n}}\n{P}(s);')
    return out(code, run, extra=["kiçik", "orta", "böyük", "kiçikorta", "ortaböyük"])


def b_array(r):
    xs = r.sample(range(1, 30), 5)
    i, j = r.randint(0, 4), r.randint(0, 4)
    code = cs(f"int[] a = {{ {', '.join(map(str, xs))} }};\n{W}(a[{i}] + a[{j}] + a.Length);")
    run = jv(f"int[] a = {{ {', '.join(map(str, xs))} }};\n{P}(a[{i}] + a[{j}] + a.length);")
    return out(code, run)


def bf_op(r):
    a, b = r.randint(10, 30), r.randint(3, 7)
    ops = ["+", "-", "*", "/", "%"]
    op = r.choice(ops)
    return fill(cs(f"int a = {a}, b = {b};\n{W}(a ___ b);"), jv(f"int a = {a}, b = {b};\n{P}(a ___ b);"), [op] + [o for o in ops if o != op])


def bf_cmp(r):
    n = r.randint(4, 9)
    return fill(cs(f"int c = 0;\nfor (int i = 0; i ___ {n}; i++)\n    c++;\n{W}(c);"), jv(f"int c = 0;\nfor (int i = 0; i ___ {n}; i++)\n    c++;\n{P}(c);"),
                ["<", "<=", ">", ">=", "=="])


def bo_num(r):
    a, b, c = r.randint(2, 9), r.randint(2, 9), r.randint(2, 5)
    body = f"int x = {a};\nx += {b};\nx *= {c};\nx %= 7;\n{{W}}(x);"
    return out(cs(body.replace("{W}", W)), jv(body.replace("{W}", P)))


def bo_while(r):
    n = r.randint(20, 90)
    d = r.choice([2, 3])
    body = f"int n = {n}, k = 0;\nwhile (n > 0)\n{{\n    n /= {d};\n    k++;\n}}\n{{W}}(k);"
    return out(cs(body.replace("{W}", W)), jv(body.replace("{W}", P)))


# ======================= ORTA =======================
def m_list(r):
    xs = r.sample(range(1, 30), 4)
    v = r.randint(30, 60)
    code = cs(f"var a = new List<int> {{ {', '.join(map(str, xs))} }};\na.Insert(1, {v});\na.Remove({xs[2]});\na.RemoveAt(0);\n{W}(string.Join(\",\", a) + \" \" + a.Count);",
              using=("System", "System.Collections.Generic"))
    run = jv(f"List<Integer> a = new ArrayList<>(List.of({', '.join(map(str, xs))}));\na.add(1, {v});\na.remove(Integer.valueOf({xs[2]}));\na.remove(0);\n"
             f"StringBuilder sb = new StringBuilder();\nfor (int i = 0; i < a.size(); i++) {{ if (i > 0) sb.append(\",\"); sb.append(a.get(i)); }}\n{P}(sb + \" \" + a.size());",
             imports="import java.util.*;")
    return out(code, run, why="Remove(x) dəyərə görə, RemoveAt(i) isə indeksə görə silir.")


def m_dict(r):
    w = r.choice(["banana", "mississippi", "abracadabra", "programming", "kakadu"])
    code = cs(f'var d = new Dictionary<char, int>();\nforeach (char c in "{w}")\n{{\n    if (d.ContainsKey(c)) d[c]++;\n    else d[c] = 1;\n}}\n{W}(d.Count + " " + d.Values.Max());',
              using=("System", "System.Collections.Generic", "System.Linq"))
    run = jv(f'Map<Character, Integer> d = new HashMap<>();\nfor (char c : "{w}".toCharArray()) d.put(c, d.getOrDefault(c, 0) + 1);\n{P}(d.size() + " " + Collections.max(d.values()));',
             imports="import java.util.*;")
    return out(code, run)


def m_linq(r):
    xs = r.sample(range(1, 20), 6)
    m = r.choice([2, 3])
    k = r.randint(0, 1)
    if k == 0:
        code = cs(f"int[] a = {{ {', '.join(map(str, xs))} }};\nvar q = a.Where(x => x % {m} == 0).Select(x => x * x);\n{W}(q.Sum() + \" \" + q.Count());",
                  using=("System", "System.Linq"))
        run = jv(f"int[] a = {{ {', '.join(map(str, xs))} }};\nint s = 0, c = 0;\nfor (int x : a) if (x % {m} == 0) {{ s += x * x; c++; }}\n{P}(s + \" \" + c);")
    else:
        code = cs(f"int[] a = {{ {', '.join(map(str, xs))} }};\nvar q = a.OrderByDescending(x => x).Skip(1).Take(3);\n{W}(string.Join(\" \", q));",
                  using=("System", "System.Linq"))
        srt = sorted(xs, reverse=True)[1:4]
        run = jv(f'{P}("{" ".join(map(str, srt))}");')
    return out(code, run)


def m_ref_out(r):
    a, b = r.randint(1, 9), r.randint(1, 9)
    members = "static void F(int x, ref int y, out int z)\n{\n    x += 10;\n    y += 10;\n    z = x + y;\n}"
    code = cs(f"int a = {a}, b = {b}, c;\nF(a, ref b, out c);\n{W}(a + \" \" + b + \" \" + c);", members)
    run = jv(f'{P}({a} + " " + {b + 10} + " " + {a + 10 + b + 10});')
    return out(code, run, extra=[f"{a + 10} {b + 10} {a + b + 20}", f"{a} {b} {a + b}", f"{a} {b + 10} {a + b + 10}", f"{a + 10} {b} {a + b + 10}"],
               why="ref və out parametrləri çağıran tərəfin dəyişəninə istinad edir; adi parametr isə surətdir.")


def m_struct(r):
    a, b = r.randint(1, 9), r.randint(1, 9)
    pre = "struct P\n{\n    public int X;\n}\n\nclass C\n{\n    public int X;\n}"
    code = cs(f"P p1 = new P {{ X = {a} }};\nP p2 = p1;\np2.X = {b};\nC c1 = new C {{ X = {a} }};\nC c2 = c1;\nc2.X = {b};\n{W}(p1.X + \" \" + c1.X);", pre=pre)
    run = jv(f'{P}({a} + " " + {b});')
    return out(code, run, extra=[f"{a} {a}", f"{b} {b}", f"{b} {a}", f"{a + b} {b}"],
               why="struct dəyər tipidir (mənimsətmədə surət çıxarılır), class isə istinad tipidir.")


def m_nullable(r):
    a = r.randint(1, 9)
    k = r.randint(0, 1)
    if k == 0:
        code = cs(f"int? x = null;\nint? y = {a};\nint s = (x ?? 10) + (y ?? 10);\n{W}(s + \" \" + (x.HasValue ? 1 : 0));")
        run = jv(f'{P}({10 + a} + " " + 0);')
    else:
        code = cs(f'string s = null;\nstring t = s ?? "boş";\nint n = s?.Length ?? -{a};\n{W}(t + " " + n);')
        run = jv(f'{P}("boş" + " " + {-a});')
    return out(code, run, why="?? sol tərəf null olanda sağ tərəfi qaytarır; ?. null olanda null qaytarır.")


def m_property(r):
    a, b = r.randint(1, 9), r.randint(10, 20)
    pre = (f"class Box\n{{\n    private int w;\n    public int W\n    {{\n        get {{ return w; }}\n        set {{ w = value < 0 ? 0 : value; }}\n    }}\n"
           f"    public int Area => W * W;\n}}")
    code = cs(f"var b = new Box();\nb.W = -{a};\nint x = b.Area;\nb.W = {b % 10 + 2};\n{W}(x + \" \" + b.Area);", pre=pre)
    run = jv(f'{P}({0} + " " + {(b % 10 + 2) ** 2});')
    return out(code, run)


def m_static(r):
    a = r.randint(1, 5)
    pre = f"class C\n{{\n    public static int Count = 0;\n    public int Id;\n    public C()\n    {{\n        Count++;\n        Id = Count * {a};\n    }}\n}}"
    code = cs(f"var x = new C();\nvar y = new C();\n{W}(x.Id + \" \" + y.Id + \" \" + C.Count);", pre=pre)
    run = jv(f'{P}({a} + " " + {2 * a} + " " + 2);')
    return out(code, run)


def m_exception(r):
    a = r.choice([0, 2])
    i = r.choice([1, 5])
    code = cs(f'int[] arr = {{ 4, 8, 6 }};\nstring s = "";\ntry\n{{\n    s += "T";\n    int v = arr[{i}] / {a};\n    s += v;\n}}\ncatch (DivideByZeroException)\n{{\n    s += "D";\n}}\n'
              f'catch (IndexOutOfRangeException)\n{{\n    s += "I";\n}}\nfinally\n{{\n    s += "F";\n}}\n{W}(s);')
    run = jv(f'int[] arr = {{4, 8, 6}};\nString s = "";\ntry {{\n    s += "T";\n    int v = arr[{i}] / {a};\n    s += v;\n}} catch (ArithmeticException e) {{\n    s += "D";\n}} catch (ArrayIndexOutOfBoundsException e) {{\n'
             f'    s += "I";\n}} finally {{\n    s += "F";\n}}\n{P}(s);')
    return out(code, run, extra=["TDF", "TIF", "T4F", "TF", "DF", "IF", "TD", "TI"])


def m_nested(r):
    n = r.randint(3, 5)
    body = f"int c = 0;\nfor (int i = 0; i < {n}; i++)\n    for (int j = i; j < {n}; j++)\n        c += j;\n{{W}}(c);"
    return out(cs(body.replace("{W}", W)), jv(body.replace("{W}", P)))


def mf_op(r):
    xs = r.sample(range(1, 20), 5)
    m = r.choice([2, 3, 4])
    ops = ["%", "/", "*", "+", "-"]
    op = r.choice(ops)
    return fill(cs(f"int[] a = {{ {', '.join(map(str, xs))} }};\nint s = 0;\nforeach (int x in a)\n    s += x ___ {m};\n{W}(s);"),
                jv(f"int[] a = {{ {', '.join(map(str, xs))} }};\nint s = 0;\nfor (int x : a)\n    s += x ___ {m};\n{P}(s);"), [op] + [o for o in ops if o != op])


# ======================= İRƏLİ =======================
def a_virtual_new(r):
    pre = ('class A\n{\n    public virtual string F() => "A";\n    public string G() => "a";\n}\n\n'
           'class B : A\n{\n    public override string F() => "B";\n    public new string G() => "b";\n}')
    k = r.randint(0, 1)
    if k == 0:
        code = cs(f"A x = new B();\n{W}(x.F() + x.G());", pre=pre)
        ans = "Ba"
    else:
        code = cs(f"B y = new B();\nA x = y;\n{W}(y.F() + y.G() + x.F() + x.G());", pre=pre)
        ans = "BbBa"
    return out(code, jv(f'{P}("{ans}");'), extra=["Aa", "Bb", "Ba", "Ab", "BbBb", "BbBa", "BaBa", "AaAa"],
               why="override real tipə görə işləyir; new ilə gizlədilmiş metod isə dəyişənin elan olunmuş tipinə görə seçilir.")


def a_ctor_chain(r):
    pre = ('class A\n{\n    public A() { Console.Write("A"); }\n    public A(int x) : this() { Console.Write("a" + x); }\n}\n\n'
           'class B : A\n{\n    public B() : base(5) { Console.Write("B"); }\n    public B(int x) { Console.Write("b" + x); }\n}')
    k = r.randint(0, 1)
    code = cs(["new B();\nConsole.WriteLine();", "new B(3);\nConsole.WriteLine();"][k], pre=pre)
    ans = ["Aa5B", "Ab3"][k]
    return out(code, jv(f'{P}("{ans}");'), extra=["Aa5B", "Ab3", "a5AB", "B", "b3", "AB", "Aa5b3", "Ba5A"],
               why="Konstruktor base(...) göstərmirsə, baza sinfin parametrsiz konstruktoru avtomatik çağırılır.")


def a_static_ctor(r):
    n = r.randint(2, 3)
    pre = ('class A\n{\n    static A() { Console.Write("S"); }\n    public A() { Console.Write("C"); }\n}')
    code = cs("new A();\n" * n + "Console.WriteLine();", pre=pre)
    ans = "S" + "C" * n
    return out(code, jv(f'{P}("{ans}");'), extra=["SC" * n, "C" * n + "S", "S" + "C" * (n + 1), "C" * n, "S" * n + "C" * n],
               why="Statik konstruktor sinfə ilk müraciətdə yalnız bir dəfə işləyir.")


def a_finally_return(r):
    a = r.randint(1, 9)
    members = f"static int F()\n{{\n    int x = {a};\n    try\n    {{\n        return x;\n    }}\n    finally\n    {{\n        x += 10;\n    }}\n}}"
    code = cs(f"{W}(F() * 2);", members)
    return out(code, jv(f"{P}({a * 2});"), extra=[str(a * 2 + 20), str(a + 10), str(a), str((a + 10) * 2)],
               why="return olunacaq dəyər finally-dən əvvəl hesablanıb saxlanılır; finally-də x-in dəyişməsi ona təsir etmir.")


def a_closure(r):
    n = r.randint(3, 5)
    code = cs(f"var fs = new List<Func<int>>();\nfor (int i = 0; i < {n}; i++)\n{{\n    fs.Add(() => i);\n}}\nint s = 0;\nforeach (var f in fs) s += f();\n{W}(s);",
              using=("System", "System.Collections.Generic"))
    ans = n * n
    return out(code, jv(f"{P}({ans});"), extra=[str(n * (n - 1) // 2), str(n * (n - 1)), str(n), str((n - 1) * n + n)],
               why="for dövrünün i dəyişəni bütün iterasiyalar üçün bir dənədir; lambdalar onu çağırış anında oxuyur (i = n).")


def a_foreach_closure(r):
    n = r.randint(3, 5)
    code = cs(f"var fs = new List<Func<int>>();\nforeach (int i in Enumerable.Range(0, {n}))\n{{\n    fs.Add(() => i);\n}}\nint s = 0;\nforeach (var f in fs) s += f();\n{W}(s);",
              using=("System", "System.Collections.Generic", "System.Linq"))
    ans = n * (n - 1) // 2
    return out(code, jv(f"{P}({ans});"), extra=[str(n * n), str(n * (n - 1)), str(n), str(n * (n + 1) // 2)],
               why="C# 5-dən etibarən foreach dəyişəni hər iterasiya üçün yenidir; lambdalar öz dəyərlərini tutur.")


def a_linq_group(r):
    ws = r.sample(["kiwi", "apple", "fig", "banana", "plum", "cherry", "date", "pear", "mango"], 6)
    code = cs(f"string[] w = {{ {', '.join(chr(34) + x + chr(34) for x in ws)} }};\nvar g = w.GroupBy(x => x.Length).OrderByDescending(x => x.Count()).ThenBy(x => x.Key).First();\n{W}(g.Key + \" \" + g.Count());",
              using=("System", "System.Linq"))
    from collections import Counter
    c = Counter(len(x) for x in ws)
    best = sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[0]
    return out(code, jv(f'{P}("{best[0]} {best[1]}");'))


def a_recursion(r):
    k = r.randint(0, 1)
    if k == 0:
        n = r.randint(1000, 99999)
        code = cs(f"{W}(F({n}));", "static int F(int n) => n == 0 ? 0 : n % 10 + F(n / 10);")
        run = jv(f"{P}(f({n}));", "static int f(int n) { return n == 0 ? 0 : n % 10 + f(n / 10); }")
    else:
        m = r.randint(5, 9)
        code = cs(f"{W}(F({m}));", "static int F(int n) => n <= 1 ? n : F(n - 1) + F(n - 2);")
        run = jv(f"{P}(f({m}));", "static int f(int n) { return n <= 1 ? n : f(n - 1) + f(n - 2); }")
    return out(code, run)


def a_overflow(r):
    k = r.randint(0, 1)
    if k == 0:
        code = cs("int x = int.MaxValue;\nx++;\nConsole.WriteLine(x == int.MinValue ? 1 : 0);")
        run = jv(f"int x = Integer.MAX_VALUE;\nx++;\n{P}(x == Integer.MIN_VALUE ? 1 : 0);")
    else:
        code = cs("byte b = 250;\nb += 10;\nConsole.WriteLine(b);")
        run = jv(f"int b = 250;\nb = (b + 10) & 0xFF;\n{P}(b);")
    return out(code, run, extra=["1", "0", "260", "4", "-6", "255"],
               why="Defolt (unchecked) kontekstdə tam ədəd daşanda dəyər «dövr edir».")


def a_bits(r):
    a, b = r.randint(5, 60), r.randint(1, 15)
    op = r.choice(["&", "|", "^", "<<", ">>"])
    if op in ("<<", ">>"):
        b = r.randint(1, 3)
    return out(cs(f"{W}({a} {op} {b});"), jv(f"{P}({a} {op} {b});"))


def a_yield(r):
    n = r.randint(4, 7)
    code = cs(f"foreach (var x in Gen({n}).Skip(1))\n    Console.Write(x + \" \");\nConsole.WriteLine();",
              "static IEnumerable<int> Gen(int n)\n{\n    for (int i = 0; i < n; i++)\n        if (i % 2 == 1)\n            yield return i * i;\n}",
              using=("System", "System.Collections.Generic", "System.Linq"))
    vals = [i * i for i in range(n) if i % 2 == 1][1:]
    return out(code, jv(f'{P}("{" ".join(map(str, vals))}");'))


def af_kw(r):
    pre = ('class A\n{\n    public ___ string Name() => "A";\n}\n\nclass B : A\n{\n    public override string Name() => "B";\n}')
    code = cs("A x = new B();\nConsole.WriteLine(x.Name());", pre=pre)
    return dict(kind="mcq", lang=L, code=code, t="Kodun kompilyasiya olunub «B» çap etməsi üçün ___ yerinə hansı açar söz yazılmalıdır?",
                a="virtual", d=["static", "sealed", "new", "const"])


def af_num(r):
    t = r.randint(2, 6)
    code = cs(f"{W}(F(___) % 7);", "static int F(int n) => n <= 1 ? 1 : n * F(n - 1);")
    run = jv(f"{P}(f(___) % 7);", "static int f(int n) { return n <= 1 ? 1 : n * f(n - 1); }")
    return fill(code, run, [str(t)] + [str(x) for x in range(0, 9) if x != t][:4], space=[str(x) for x in range(0, 12) if x != t],
                ask="Proqramın çıxışı «{out}» olması üçün ___ yerinə hansı tam ədəd yazılmalıdır?")


BEGIN_C = [("arith", b_arith), ("concat", b_concat), ("interp", b_interp), ("incr", b_incr), ("str", b_string), ("loop", b_loop),
           ("cast", b_cast), ("char", b_char), ("if", b_if), ("switch", b_switch), ("fop", bf_op), ("fcmp", bf_cmp)]
BEGIN_O = [("arith", b_arith), ("loop", b_loop), ("num", bo_num), ("while", bo_while), ("arr", b_array), ("incr", b_incr)]
MID_C = [("list", m_list), ("dict", m_dict), ("linq", m_linq), ("ref", m_ref_out), ("struct", m_struct), ("null", m_nullable),
         ("prop", m_property), ("exc", m_exception), ("fop", mf_op)]
MID_O = [("dict", m_dict), ("linq", m_linq), ("static", m_static), ("nest", m_nested), ("list", m_list), ("prop", m_property)]
ADV_C = [("vn", a_virtual_new), ("ctor", a_ctor_chain), ("sctor", a_static_ctor), ("fin", a_finally_return), ("clo", a_closure),
         ("fclo", a_foreach_closure), ("ovf", a_overflow), ("fkw", af_kw), ("grp", a_linq_group), ("rec", a_recursion), ("bits", a_bits)]
ADV_O = [("rec", a_recursion), ("grp", a_linq_group), ("bits", a_bits), ("yield", a_yield), ("fnum", af_num), ("clo", a_closure),
         ("fclo", a_foreach_closure), ("fin", a_finally_return)]

K_BEGIN = mcqs([
    ("C# proqramının icrası hansı metoddan başlayır?", "Main", ["Start", "Run", "Init", "Begin"]),
    ("Konsola yazıb yeni sətrə keçən metod hansıdır?", "Console.WriteLine()", ["Console.Write()", "print()", "Console.Print()", "System.out.println()"]),
    ("Konsoldan bir sətir oxuyan metod hansıdır?", "Console.ReadLine()", ["Console.Read()", "Console.Input()", "input()", "Console.GetLine()"]),
    ("C#-da sətir (mətn) tipi hansıdır?", "string", ["char", "text", "str", "String[]"]),
    ("Kompilyator tərəfindən tipi avtomatik müəyyən olunan lokal dəyişən hansı açar sözlə elan olunur?", "var", ["let", "auto", "dim", "dynamic type"]),
    ("Sətrin uzunluğunu hansı xassə verir?", "Length", ["Size", "Count()", "length()", "Len"]),
    ("Sətri tam ədədə çevirən metod hansıdır?", "int.Parse()", ["int.ToString()", "Convert.ToStr()", "parseInt()", "int.Read()"]),
    ("C# kodu .NET-də əvvəlcə nəyə kompilyasiya olunur?", "IL (aralıq dil) koduna", ["birbaşa maşın koduna", "JavaScript-ə", "Java bayt-koduna", "HTML-ə"]),
    ("C#-da massivin elementlərinin sayını hansı xassə verir?", "Length", ["Count", "Size", "length()", "Items"]),
    ("Sabit (dəyişməyən) dəyər hansı açar sözlə elan olunur?", "const", ["final", "static", "let", "fixed"]),
    ("bool tipinin dəyərləri hansılardır?", "true və false", ["yes və no", "1 və 0 sətirləri", "T və F", "on və off"]),
    ("Kolleksiyanın hər elementi üzərində dövr üçün hansı açar söz istifadə olunur?", "foreach", ["forall", "each", "loop", "iterate"]),
])
K_MID = mcqs([
    ("class ilə struct arasındakı əsas fərq nədir?", "class istinad tipidir, struct dəyər tipidir", ["fərq yoxdur", "struct metodları ola bilməz", "class-dan miras almaq olmaz", "struct həmişə heap-də saxlanılır"]),
    ("Xassə (property) nədir?", "get/set aksessorları ilə sahəyə nəzarətli giriş", ["statik metod", "sinfin konstruktoru", "interfeysin adı", "namespace"]),
    ("Interfeysdə adətən nə olur?", "metodların və xassələrin imzaları (müqavilə)", ["yalnız sahələr", "konstruktorlar", "yalnız statik dəyişənlər", "Main metodu"]),
    ("Sinif neçə sinifdən birbaşa miras ala bilər?", "bir", ["iki", "istənilən sayda", "heç birindən", "yalnız interfeyslərdən iki"]),
    ("using (var f = File.OpenRead(...)) {...} konstruksiyası nəyi təmin edir?", "blokdan çıxanda Dispose()-un avtomatik çağırılmasını", ["faylın şifrələnməsini", "faylın sürətli oxunmasını", "xətaların susdurulmasını", "faylın silinməsini"]),
    ("LINQ-də Where metodu nə edir?", "şərtə uyğun elementləri süzür", ["elementləri sıralayır", "elementləri qruplaşdırır", "elementlərin cəmini hesablayır", "ilk elementi qaytarır"]),
    ("List<T> ilə massiv arasındakı əsas fərq nədir?", "List-in ölçüsü dinamik dəyişir", ["massiv generic ola bilməz", "List indeksləmə dəstəkləmir", "massivin ölçüsü avtomatik artır", "fərq yoxdur"]),
    ("Nullable dəyər tipi necə elan olunur?", "int? x;", ["int x = null!;", "nullable int x;", "int! x;", "Nullable x;"]),
    ("private giriş modifikatoru nə deməkdir?", "üzvə yalnız həmin sinfin içindən müraciət oluna bilər", ["üzvə hər yerdən müraciət olunur", "üzv yalnız alt siniflərdə görünür", "üzv yalnız eyni layihədə görünür", "üzv statik olur"]),
    ("C#-da abstract sinif haqqında hansı doğrudur?", "ondan birbaşa obyekt yaratmaq olmaz", ["bütün metodları abstrakt olmalıdır", "konstruktoru ola bilməz", "miras alına bilməz", "interfeys ilə eynidir"]),
    ("C#-da metodun eyni adla, fərqli parametrlərlə təkrar təyin olunması necə adlanır?", "overloading", ["overriding", "hiding", "boxing", "casting"]),
])
K_ADV = mcqs([
    ("async metodda await nə edir?", "tapşırıq bitənə qədər thread-i bloklamadan metodun icrasını dayandırır", ["thread-i tam bloklayır", "yeni proses yaradır", "tapşırığı ləğv edir", "metodu sinxron edir"]),
    ("IEnumerable<T> ilə IQueryable<T> arasındakı əsas fərq nədir?", "IQueryable sorğunu mənbəyə (məs. verilənlər bazasına) ötürülən ifadə ağacı kimi saxlayır", ["fərq yoxdur", "IEnumerable yalnız massivlər üçündür", "IQueryable yaddaşda işləyir, IEnumerable bazada", "IEnumerable sıralama dəstəkləmir"]),
    ("LINQ sorğularının gecikmiş icrası (deferred execution) nə deməkdir?", "sorğu nəticə tələb olunana (məs. foreach, ToList) qədər icra olunmur", ["sorğu həmişə dərhal icra olunur", "sorğu yalnız bir dəfə yaradıla bilər", "sorğu ayrıca thread-də işləyir", "sorğu nəticəni keşləyir"]),
    ("Garbage Collector nəyi təmizləyir?", "heç bir istinadı qalmayan idarə olunan (managed) obyektləri", ["stack-dəki bütün dəyişənləri", "açıq faylları", "statik sahələri", "struct tipli bütün dəyərləri"]),
    ("Boxing nədir?", "dəyər tipinin object (istinad tipi) kimi heap-də sarınması", ["sinfin interfeysə çevrilməsi", "string-in char massivinə çevrilməsi", "obyektin silinməsi", "metodun paketlənməsi"]),
    ("delegate nədir?", "metoda istinad saxlayan tip", ["sinfin alt tipi", "xüsusi kolleksiya", "istisna tipi", "namespace"]),
    ("sealed açar sözü sinfə tətbiq olunanda nə edir?", "sinifdən miras almağı qadağan edir", ["sinfi abstrakt edir", "sinfi statik edir", "sinfin obyektlərini dəyişməz edir", "sinfi gizli edir"]),
    ("record tipinin əsas xüsusiyyəti nədir?", "dəyərə əsaslanan bərabərlik (Equals) və qısa sintaksis", ["yalnız statik üzvlərə malikdir", "miras ala bilməz və verə bilməz", "həmişə struct-dır", "xassələri ola bilməz"]),
    ("lock ifadəsi nə üçün istifadə olunur?", "eyni anda yalnız bir thread-in kritik bölməyə daxil olması üçün", ["dəyişəni sabit etmək üçün", "faylı bağlamaq üçün", "obyekti silmək üçün", "istisnaları tutmaq üçün"]),
    ("Extension method (genişlənmə metodu) necə təyin olunur?", "statik sinifdə, ilk parametri this ilə işarələnmiş statik metod kimi", ["sinfin içində virtual metod kimi", "interfeysdə default metod kimi", "partial sinifdə private metod kimi", "yalnız struct-larda"]),
])
BEGIN_C += K_BEGIN
MID_C += K_MID
ADV_C += K_ADV
LEVELS = {"beginner": (BEGIN_C, BEGIN_O), "intermediate": (MID_C, MID_O), "advanced": (ADV_C, ADV_O)}


# ======================= 2-ci dəst =======================
def m2_replace(r):
    w = r.choice(["banana", "kitabxana", "alma-armud", "proqramlasdirma", "abracadabra"])
    a = r.choice(sorted(set(w) - {"-"}))
    b = r.choice(["*", "#", "xx"])
    code = cs(f'string s = "{w}";\nstring t = s.Replace("{a}", "{b}");\n{W}(t + " " + (t.Length - s.Length));')
    run = jv(f'String s = "{w}";\nString t = s.replace("{a}", "{b}");\n{P}(t + " " + (t.length() - s.length()));')
    return out(code, run)


def m2_digits(r):
    n = r.randint(1000, 99999)
    k = r.randint(0, 1)
    if k == 0:
        body = f"int n = {n}, rev = 0;\nwhile (n > 0)\n{{\n    rev = rev * 10 + n % 10;\n    n /= 10;\n}}\n{{W}}(rev % 1000);"
    else:
        body = f"int n = {n}, p = 1;\nwhile (n > 0)\n{{\n    int d = n % 10;\n    if (d != 0) p *= d;\n    n /= 10;\n}}\n{{W}}(p);"
    return out(cs(body.replace("{W}", W)), jv(body.replace("{W}", P)))


def m2_foreach(r):
    xs = r.sample(range(1, 30), 6)
    m = r.choice([3, 4, 5])
    code = cs(f"int[] a = {{ {', '.join(map(str, xs))} }};\nint s = 0;\nforeach (int x in a)\n{{\n    if (x % {m} == 0) continue;\n    if (x > 25) break;\n    s += x;\n}}\n{W}(s);")
    run = jv(f"int[] a = {{ {', '.join(map(str, xs))} }};\nint s = 0;\nfor (int x : a) {{\n    if (x % {m} == 0) continue;\n    if (x > 25) break;\n    s += x;\n}}\n{P}(s);")
    return out(code, run)


def a2_struct_param(r):
    a, b = r.randint(1, 9), r.randint(1, 9)
    pre = "struct P\n{\n    public int X;\n}\n\nclass C\n{\n    public int X;\n}"
    members = f"static void Inc(P p, C c)\n{{\n    p.X += {b};\n    c.X += {b};\n}}\n\nstatic void IncRef(ref P p)\n{{\n    p.X *= 2;\n}}"
    code = cs(f"var p = new P {{ X = {a} }};\nvar c = new C {{ X = {a} }};\nInc(p, c);\nIncRef(ref p);\n{W}(p.X + \" \" + c.X);", members, pre=pre)
    ans = f"{2 * a} {a + b}"
    return out(code, jv(f'{P}("{ans}");'), extra=[f"{2 * (a + b)} {a + b}", f"{a} {a + b}", f"{2 * a} {a}", f"{a + b} {a + b}", f"{2 * (a + b)} {2 * (a + b)}"],
               why="struct metoda surət kimi ötürülür (ref olmadan dəyişiklik itir), class isə istinad kimi.")


def a2_aggregate(r):
    xs = r.sample(range(1, 9), 4)
    k = r.randint(0, 1)
    if k == 0:
        code = cs(f"int[] a = {{ {', '.join(map(str, xs))} }};\nint r = a.Aggregate(1, (acc, x) => acc * x - 1);\n{W}(r);", using=("System", "System.Linq"))
        acc = 1
        for x in xs:
            acc = acc * x - 1
    else:
        code = cs(f"int[] a = {{ {', '.join(map(str, xs))} }};\nint r = a.Aggregate((acc, x) => acc * 10 + x);\n{W}(r);", using=("System", "System.Linq"))
        acc = xs[0]
        for x in xs[1:]:
            acc = acc * 10 + x
    return out(code, jv(f"{P}({acc});"), why="Aggregate elementləri soldan sağa toplayıcı funksiya ilə birləşdirir; başlanğıc dəyər verilməyibsə, ilk element götürülür.")


def a2_string_ops(r):
    ws = r.sample(["kiwi", "apple", "fig", "banana", "plum", "cherry", "date", "pear"], 5)
    n = r.randint(3, 5)
    code = cs(f"string[] w = {{ {', '.join(chr(34) + x + chr(34) for x in ws)} }};\nvar q = w.Where(x => x.Length > {n - 1}).Select(x => x.Substring(0, 2));\n{W}(string.Join(\"-\", q));",
              using=("System", "System.Linq"))
    ans = "-".join(x[:2] for x in ws if len(x) > n - 1)
    if not ans:
        raise Bad
    return out(code, jv(f'{P}("{ans}");'))


K2_BEGIN = mcqs([
    ("C#-da tək sətirlik şərh necə yazılır?", "// şərh", ["# şərh", "<!-- şərh -->", "-- şərh", "' şərh"]),
    ("Hansı tip həqiqi (kəsr) ədəd saxlayır?", "double", ["int", "char", "bool", "string"]),
    ("Math.Max(4, 9) nəyə bərabərdir?", "9", ["4", "13", "4.9", "true"]),
    ("Sətri böyük hərflərə çevirən metod hansıdır?", "ToUpper()", ["Upper()", "toUpperCase()", "Capitalize()", "MakeUpper()"]),
    ("int x = 17 / 5; ifadəsindən sonra x nəyə bərabərdir?", "3", ["3.4", "4", "2", "xəta verir"]),
    ("«və» məntiqi operatoru necə yazılır?", "&&", ["and", "&", "||", "AND"]),
    ("Sinif hansı açar sözlə təyin olunur?", "class", ["struct-only", "object", "type", "define"]),
    ("Hansı dövr kolleksiyanın elementlərini indekssiz gəzir?", "foreach", ["for", "while", "do-while", "switch"]),
    ("C#-da massiv necə elan olunur?", "int[] a = new int[5];", ["int a[5];", "array<int> a = 5;", "int a = new int[5];", "int[5] a;"]),
    ("Konsolda kursoru yeni sətrə keçirmədən yazan metod hansıdır?", "Console.Write()", ["Console.WriteLine()", "Console.Print()", "Console.Out()", "Console.Line()"]),
], tid="k2")
K2_MID = mcqs([
    ("Dictionary-də açarın olub-olmadığını yoxlayan metod hansıdır?", "ContainsKey()", ["HasKey()", "Exists()", "KeyExists()", "Find()"]),
    ("string.IsNullOrEmpty(s) nəyi yoxlayır?", "sətrin null və ya boş olmasını", ["sətrin yalnız boşluqlardan ibarət olmasını", "sətrin rəqəm olmasını", "sətrin uzunluğunun 1 olmasını", "sətrin böyük hərfli olmasını"]),
    ("Hansı LINQ metodu elementləri artan sırada düzür?", "OrderBy()", ["SortBy()", "OrderByDescending()", "Arrange()", "GroupBy()"]),
    ("Hansı LINQ metodu ilk elementi, yoxdursa defolt dəyəri qaytarır?", "FirstOrDefault()", ["First()", "Single()", "Take(1)", "ElementAt(0)"]),
    ("override açar sözü nə üçün istifadə olunur?", "baza sinfin virtual metodunu alt sinifdə yenidən təyin etmək üçün", ["yeni metod əlavə etmək üçün", "metodu statik etmək üçün", "sinfi abstrakt etmək üçün", "metodu gizlətmək üçün"]),
    ("interface ilə abstract class arasındakı əsas fərqlərdən biri hansıdır?", "sinif bir neçə interfeysi implement edə bilər, amma yalnız bir sinifdən miras ala bilər", ["interfeysdə metod ola bilməz", "abstrakt sinifdən obyekt yaratmaq olar", "fərq yoxdur", "interfeys sahələr saxlayır"]),
    ("StringBuilder-in string-dən üstünlüyü nədir?", "çoxlu dəyişikliklərdə hər dəfə yeni obyekt yaratmır", ["daha az metodu var", "dəyişdirilə bilməz", "yalnız rəqəmləri saxlayır", "thread-təhlükəsizdir və sürətlidir həmişə"]),
    ("Hansı ifadə istisnanı tutmaq üçündür?", "try { } catch (Exception e) { }", ["try { } except { }", "catch { } try { }", "on error { }", "try { } handle { }"]),
    ("readonly sahə haqqında hansı doğrudur?", "dəyəri yalnız elanda və ya konstruktorda verilə bilər", ["heç vaxt dəyər ala bilməz", "istənilən metodda dəyişdirilə bilər", "yalnız statik ola bilər", "const ilə eynidir"]),
    ("namespace nə üçün istifadə olunur?", "tipləri məntiqi qruplaşdırmaq və ad toqquşmalarının qarşısını almaq üçün", ["proqramı sürətləndirmək üçün", "yaddaşı idarə etmək üçün", "istisnaları tutmaq üçün", "faylları birləşdirmək üçün"]),
], tid="k2")
K2_ADV = mcqs([
    ("Task.Run nə edir?", "işi thread hovuzunda asinxron icra üçün planlaşdırır", ["yeni proses yaradır", "işi sinxron icra edir", "thread-i dayandırır", "metodu kompilyasiya edir"]),
    ("ConfigureAwait(false) nə üçün istifadə olunur?", "await-dən sonra davamın ilkin sinxronizasiya kontekstində işləməsini tələb etməmək üçün", ["tapşırığı ləğv etmək üçün", "tapşırığı sinxron etmək üçün", "istisnaları gizlətmək üçün", "tapşırığı təkrar işlətmək üçün"]),
    ("IDisposable interfeysi hansı metodu tələb edir?", "Dispose()", ["Close()", "Finalize()", "Free()", "Release()"]),
    ("Span<T> tipinin əsas üstünlüyü nədir?", "yaddaşın ardıcıl hissəsini yeni ayrılma etmədən təhlükəsiz təqdim edir", ["avtomatik paralel işləyir", "elementləri sıralayır", "verilənlər bazasına yazır", "obyektləri seriallaşdırır"]),
    ("event açar sözü delegate ilə müqayisədə nəyi məhdudlaşdırır?", "xaricdən yalnız += və -= ilə abunə olmağa icazə verir, birbaşa çağırmağa yox", ["delegate-in tipini", "metodların sayını", "sinfin varisliyini", "heç nəyi"]),
    ("Pattern matching-də is ifadəsi ilə hansı yoxlama aparıla bilər?", "obj is string s && s.Length > 0", ["obj typeof string", "obj == typeof(string)", "obj as string == true", "obj.is(string)"]),
    ("init aksessoru (C# 9) nə imkan verir?", "xassəyə yalnız obyekt yaradılarkən dəyər vermək", ["xassəni yalnız statik etmək", "xassəni hesablanan etmək", "xassəni gizlətmək", "xassəyə istənilən vaxt dəyər vermək"]),
    ("Generic constraint where T : class nəyi tələb edir?", "T istinad tipi olmalıdır", ["T dəyər tipi olmalıdır", "T-nin parametrsiz konstruktoru olmalıdır", "T string olmalıdır", "T interfeys olmalıdır"]),
], tid="k2")
LEVELS2 = {"beginner": (BEGIN_C + K2_BEGIN, BEGIN_O),
           "intermediate": (MID_C + [("rep", m2_replace), ("dig", m2_digits), ("fe", m2_foreach)] + K2_MID, MID_O + [("rep", m2_replace), ("dig", m2_digits), ("fe", m2_foreach)]),
           "advanced": (ADV_C + [("sp", a2_struct_param), ("agg", a2_aggregate), ("so", a2_string_ops)] + K2_ADV, ADV_O + [("agg", a2_aggregate), ("so", a2_string_ops)])}
