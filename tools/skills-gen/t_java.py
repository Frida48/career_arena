"""Java: kod şablonları (javac + java ilə real icra) və bilik sualları."""
from skcore import Bad, mcqs

L = "java"
WORDS = ["java", "kitab", "dunya", "proqram", "alma", "istanbul", "kompyuter", "baki", "server", "telefon"]


def main(body, members=""):
    body = "\n".join("        " + l if l else "" for l in body.strip("\n").split("\n"))
    mem = ("\n" + "\n".join("    " + l if l else "" for l in members.strip("\n").split("\n")) + "\n") if members else ""
    return f"public class Main {{{mem}\n    public static void main(String[] args) {{\n{body}\n    }}\n}}"


def prog(pre, body, members=""):
    """Main sinfindən əvvəl köməkçi siniflər (pre) ola bilər."""
    return (pre.strip("\n") + "\n\n" if pre else "") + main(body, members)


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


P = "System.out.println"


# ======================= BAŞLANĞIC =======================
def b_arith(r):
    a, b, c = r.randint(7, 40), r.randint(2, 9), r.randint(1, 9)
    op = r.choice(["/", "%", "*"])
    code = main(f"int a = {a};\nint b = {b};\n{P}(a {op} b + {c});")
    muts = [main(f"{P}({a} {o} {b} + {c});") for o in ["/", "%", "*", "-"] if o != op] + [main(f"{P}({a} {op} ({b} + {c}));")]
    return out(code, muts, why="İki int-in bölünməsi tam ədəd verir, kəsr hissə atılır.")


def b_double(r):
    a, b = r.randint(7, 30), r.choice([2, 4, 5, 8])
    code = main(f"int a = {a};\ndouble x = a / {b};\ndouble y = a / {b}.0;\n{P}(x + \" \" + y);")
    muts = [main(f'{P}({a / b} + " " + {a / b});'), main(f'{P}({a // b} + " " + {a // b});'), main(f'{P}({a // b}.0 + " " + {a // b}.0);')]
    return out(code, muts, why="a / 2 əvvəlcə tam bölünür, sonra double-a çevrilir; a / 2.0 isə həqiqi bölmədir.")


def b_concat(r):
    a, b = r.randint(1, 9), r.randint(1, 9)
    k = r.randint(0, 2)
    code = main([f'{P}("S" + {a} + {b});', f'{P}({a} + {b} + "S");', f'{P}("S" + ({a} + {b}));'][k])
    extra = [f"S{a}{b}", f"S{a + b}", f"{a + b}S", f"{a}{b}S", f"S {a + b}", f"{a}{b}"]
    return out(code, extra=extra, why="«+» soldan sağa işləyir: sətirlə rastlaşandan sonra birləşdirmə olur.")


def b_incr(r):
    a = r.randint(1, 9)
    k = r.randint(0, 2)
    body = [f"int x = {a};\nint y = x++ + ++x;\n{P}(x + \" \" + y);", f"int x = {a};\nint y = x++;\ny += x--;\n{P}(x + \" \" + y);",
            f"int x = {a};\nx += x++ * 2;\n{P}(x);"][k]
    return out(main(body), why="x++ əvvəl köhnə dəyəri qaytarıb sonra artırır, ++x isə əvvəl artırır.")


def b_string(r):
    w = r.choice(WORDS)
    i, j = sorted(r.sample(range(len(w)), 2))
    k = r.randint(0, 2)
    if k == 0:
        code = main(f'String s = "{w}";\n{P}(s.substring({i}, {j}));')
        muts = [main(f'{P}("{w}".substring({i}, {j + 1}));'), main(f'{P}("{w}".substring({i + 1}, {j}));'), main(f'{P}("{w}".substring({i}));')]
    elif k == 1:
        code = main(f'String s = "{w}";\n{P}(s.length() + " " + s.charAt({i}));')
        muts = [main(f'{P}({len(w) - 1} + " " + "{w}".charAt({i}));'), main(f'{P}({len(w)} + " " + "{w}".charAt({i + 1}));')]
    else:
        code = main(f'String s = "{w}";\n{P}(s.toUpperCase().indexOf("{w[j].upper()}"));')
        muts = [main(f'{P}("{w}".indexOf("{w[j].upper()}"));'), main(f'{P}("{w}".lastIndexOf("{w[j]}"));')]
    return out(code, muts, why="substring(a, b) a indeksini daxil edir, b-ni daxil etmir.")


def b_loop(r):
    a, b, st = r.randint(0, 3), r.randint(6, 12), r.choice([1, 2, 3])
    code = main(f"int t = 0;\nfor (int i = {a}; i < {b}; i += {st}) {{\n    t += i;\n}}\n{P}(t);")
    muts = [main(f"int t = 0;\nfor (int i = {a}; i <= {b}; i += {st}) t += i;\n{P}(t);"), main(f"int t = 0;\nfor (int i = {a + 1}; i < {b}; i += {st}) t += i;\n{P}(t);"),
            main(f"int t = 0;\nfor (int i = {a}; i < {b}; i += {st}) t++;\n{P}(t);")]
    return out(code, muts)


def b_cast(r):
    v = r.choice([3.99, 7.5, -2.7, 9.01, 12.49])
    c = r.randint(65, 90)
    code = main(f"double d = {v};\nint n = (int) d;\nchar ch = (char) {c};\n{P}(n + \" \" + ch);")
    import math
    extra = [f"{round(v)} {chr(c)}", f"{math.floor(v)} {chr(c)}", f"{math.ceil(v)} {chr(c)}", f"{int(v)} {c}", f"{int(v)} {chr(c + 1)}"]
    return out(code, extra=extra, why="(int) çevrilməsi kəsr hissəni sıfıra doğru atır.")


def b_char(r):
    ch = r.choice("abcdefghk")
    k = r.randint(1, 5)
    code = main(f"char c = '{ch}';\nc += {k};\nint n = c - 'a';\n{P}(c + \" \" + n);")
    return out(code)


def b_if(r):
    x = r.randint(-5, 25)
    a, b = sorted(r.sample(range(0, 20), 2))
    code = main(f'int x = {x};\nif (x > {b}) {{\n    {P}("A");\n}} else if (x > {a}) {{\n    {P}("B");\n}} else if (x == {a}) {{\n    {P}("C");\n}} else {{\n    {P}("D");\n}}')
    return out(code, extra=["A", "B", "C", "D", "AB", "BC"])


def b_array(r):
    xs = r.sample(range(1, 30), 5)
    i, j = r.randint(0, 4), r.randint(0, 4)
    code = main(f"int[] a = {{{', '.join(map(str, xs))}}};\n{P}(a[{i}] + a[{j}] + a.length);")
    return out(code)


def b_switch(r):
    v = r.randint(1, 4)
    code = main(f'int v = {v};\nString s = "";\nswitch (v) {{\n    case 1: s += "a";\n    case 2: s += "b"; break;\n    case 3: s += "c";\n    default: s += "d";\n}}\n{P}(s);')
    return out(code, extra=["a", "b", "c", "d", "ab", "cd", "abcd", "bcd"], why="break olmayan case-dən sonra icra növbəti case-ə keçir (fall-through).")


def bf_op(r):
    a, b = r.randint(10, 30), r.randint(3, 7)
    ops = ["+", "-", "*", "/", "%"]
    op = r.choice(ops)
    return fill(main(f"int a = {a}, b = {b};\n{P}(a ___ b);"), [op] + [o for o in ops if o != op])


def bf_cmp(r):
    n = r.randint(4, 9)
    code = main(f"int c = 0;\nfor (int i = 0; i ___ {n}; i++) {{\n    c++;\n}}\n{P}(c);")
    return fill(code, ["<", "<=", ">", ">=", "=="])


def bo_num(r):
    a, b, c = r.randint(2, 9), r.randint(2, 9), r.randint(2, 5)
    return out(main(f"int x = {a};\nx += {b};\nx *= {c};\nx %= 7;\n{P}(x);"))


def bo_while(r):
    n = r.randint(20, 90)
    d = r.choice([2, 3])
    return out(main(f"int n = {n}, k = 0;\nwhile (n > 0) {{\n    n /= {d};\n    k++;\n}}\n{P}(k);"))


# ======================= ORTA =======================
def m_arraylist(r):
    xs = r.sample(range(1, 30), 4)
    v = r.randint(30, 60)
    code = prog("import java.util.*;", f"List<Integer> a = new ArrayList<>(List.of({', '.join(map(str, xs))}));\na.add(1, {v});\na.remove(Integer.valueOf({xs[2]}));\na.remove(0);\n{P}(a);")
    muts = [prog("import java.util.*;", f"List<Integer> a = new ArrayList<>(List.of({', '.join(map(str, xs))}));\na.add(1, {v});\na.remove(2);\na.remove(0);\n{P}(a);"),
            prog("import java.util.*;", f"List<Integer> a = new ArrayList<>(List.of({', '.join(map(str, xs))}));\na.add({v});\na.remove(Integer.valueOf({xs[2]}));\na.remove(0);\n{P}(a);")]
    return out(code, muts, why="remove(int) indeksə görə, remove(Object) isə dəyərə görə silir.")


def m_sb(r):
    w = r.choice(WORDS)
    code = main(f'StringBuilder sb = new StringBuilder("{w}");\nsb.reverse().append({len(w)}).insert(0, "#");\n{P}(sb.toString() + " " + sb.length());')
    return out(code)


def m_overload(r):
    a = r.randint(1, 9)
    members = ('static String f(int x) { return "int"; }\nstatic String f(long x) { return "long"; }\n'
               'static String f(double x) { return "double"; }\nstatic String f(Object x) { return "Object"; }')
    args = r.sample([f"{a}", f"{a}L", f"{a}.0", f"'{chr(97 + a)}'", f'"{a}"', f"(short) {a}"], 3)
    code = main(f"{P}(f({args[0]}) + \" \" + f({args[1]}) + \" \" + f({args[2]}));", members)
    return out(code, why="Kompilyator ən uyğun (ən dar genişləndirmə tələb edən) overload-u seçir.")


def m_poly(r):
    a, b = r.randint(1, 9), r.randint(1, 9)
    pre = (f"class Animal {{\n    int legs = {a};\n    String sound() {{ return \"...\"; }}\n    String info() {{ return sound() + legs; }}\n}}\n\n"
           f"class Dog extends Animal {{\n    int legs = {b};\n    String sound() {{ return \"Hav\"; }}\n}}")
    code = prog(pre, f"Animal x = new Dog();\n{P}(x.info() + \" \" + x.legs);")
    return out(code, extra=[f"Hav{b} {b}", f"...{a} {a}", f"Hav{a} {b}", f"...{b} {b}", f"Hav{b} {a}"],
               why="Metodlar dinamik (obyektin real tipinə görə), sahələr isə statik (dəyişənin tipinə görə) seçilir.")


def m_static(r):
    a = r.randint(1, 5)
    pre = f"class C {{\n    static int count = 0;\n    int id;\n    C() {{\n        count++;\n        id = count * {a};\n    }}\n}}"
    code = prog(pre, f"C x = new C();\nC y = new C();\n{P}(x.id + \" \" + y.id + \" \" + C.count);")
    return out(code)


def m_exception(r):
    a = r.choice([0, 2])
    i = r.choice([1, 5])
    body = (f'int[] arr = {{4, 8, 6}};\nString s = "";\ntry {{\n    s += "T";\n    int v = arr[{i}] / {a};\n    s += v;\n}} catch (ArithmeticException e) {{\n'
            f'    s += "A";\n}} catch (ArrayIndexOutOfBoundsException e) {{\n    s += "I";\n}} finally {{\n    s += "F";\n}}\n{P}(s);')
    return out(main(body), extra=["TAF", "TIF", "T4F", "TF", "AF", "IF", "TA", "TI"])


def m_hashmap(r):
    w = r.choice(["banana", "mississippi", "abracadabra", "programming", "kakadu", "lallala"])
    code = prog("import java.util.*;", f'Map<Character, Integer> m = new HashMap<>();\nfor (char c : "{w}".toCharArray()) {{\n    m.put(c, m.getOrDefault(c, 0) + 1);\n}}\n{P}(m.size() + " " + Collections.max(m.values()));')
    return out(code)


def m_ternary_short(r):
    a, b = r.randint(0, 5), r.randint(0, 5)
    code = main(f"int a = {a}, b = {b};\nboolean ok = (b != 0 && a / b > 0) || a == b;\n{P}(ok + \" \" + (ok ? a + b : a - b));")
    return out(code, extra=["true 0", "false 0", "true true", "false false", f"true {a + b}", f"false {a - b}", f"true {a - b}", f"false {a + b}"],
               why="&& qısa dövrəlidir: sol tərəf false olsa, sağ tərəf hesablanmır (sıfıra bölmə baş vermir).")


def m_nested(r):
    n = r.randint(3, 5)
    code = main(f"int c = 0;\nfor (int i = 0; i < {n}; i++) {{\n    for (int j = i; j < {n}; j++) {{\n        c++;\n    }}\n}}\n{P}(c);")
    return out(code)


def m_2d(r):
    n = r.randint(3, 4)
    code = main(f"int[][] m = new int[{n}][{n}];\nfor (int i = 0; i < {n}; i++)\n    for (int j = 0; j < {n}; j++)\n        m[i][j] = i * j;\nint s = 0;\nfor (int i = 0; i < {n}; i++) s += m[i][{n} - 1 - i];\n{P}(s);")
    return out(code)


def m_strings(r):
    a = r.choice(["java", "Java", "JAVA"])
    code = main(f'String s1 = "{a}";\nString s2 = new String("java");\n{P}(s1.equals(s2) + " " + s1.equalsIgnoreCase(s2) + " " + (s2 == "java"));')
    return out(code, extra=["true true true", "false true false", "true true false", "false false false", "false true true"],
               why="== obyekt istinadlarını, equals isə məzmunu müqayisə edir.")


def mf_method(r):
    w = r.choice(["Hello World", "java Code", "Data SCIENCE"])
    meths = ["toUpperCase()", "toLowerCase()", "trim()", "length()", "isEmpty()"]
    m = r.choice(meths[:2] + meths[3:4])
    return fill(main(f'String s = "{w}";\n{P}(s.___);'), [m] + [x for x in meths if x != m])


def mo_sb(r):
    w = r.choice(WORDS)
    k = r.randint(1, 3)
    return out(main(f'StringBuilder sb = new StringBuilder("{w}");\nsb.deleteCharAt({k}).append("!");\n{P}(sb);'))


def mo_collatz(r):
    n = r.randint(6, 40)
    return out(main(f"int n = {n}, steps = 0;\nwhile (n != 1) {{\n    n = (n % 2 == 0) ? n / 2 : 3 * n + 1;\n    steps++;\n}}\n{P}(steps);"))


def mo_vowels(r):
    w = r.choice(["programlasdirma", "informatika", "alqoritmika", "kompyuterlesme", "universitet", "texnologiya", "verilenler"])
    return out(main(f'String s = "{w}";\nint c = 0;\nfor (char ch : s.toCharArray()) {{\n    if ("aeiou".indexOf(ch) >= 0) c++;\n}}\n{P}(c * 10 + s.length());'))


def mo_evens(r):
    xs = r.sample(range(1, 40), 6)
    k = r.randint(0, 1)
    body = (f"int[] a = {{{', '.join(map(str, xs))}}};\nint s = 0;\nfor (int i = 0; i < a.length; i++) {{\n    if (a[i] % 2 == 0) s += a[i];\n    else s -= i;\n}}\n{P}(s);" if k == 0 else
            f"int[] a = {{{', '.join(map(str, xs))}}};\nint best = 0;\nfor (int i = 1; i < a.length; i++) {{\n    if (a[i] > a[best]) best = i;\n}}\n{P}(best * 100 + a[best]);")
    return out(main(body))


# ======================= İRƏLİ =======================
def a_overflow(r):
    k = r.randint(0, 2)
    body = ["int x = Integer.MAX_VALUE;\nx++;\nSystem.out.println(x == Integer.MIN_VALUE);",
            "byte b = (byte) 200;\nSystem.out.println(b);", f"long x = Integer.MAX_VALUE + {r.randint(1, 5)};\nSystem.out.println(x < 0);"][k]
    return out(main(body), extra=["true", "false", "200", "-56", "127", "-128", "56"],
               why="int 32 bitlikdir; Integer.MAX_VALUE + 1 əvvəlcə int kimi hesablanıb daşır (overflow).")


def a_finally_return(r):
    a = r.randint(1, 9)
    members = f"static int f() {{\n    int x = {a};\n    try {{\n        return x;\n    }} finally {{\n        x += 10;\n    }}\n}}"
    members2 = f"static int g() {{\n    try {{\n        return {a};\n    }} finally {{\n        return {a + 1};\n    }}\n}}"
    code = main(f"{P}(f() + \" \" + g());", members + "\n" + members2)
    return out(code, why="return dəyəri finally-dən əvvəl yadda saxlanılır; finally-dəki return isə onu əvəz edir.")


def a_static_init(r):
    pre = ("class A {\n    static { System.out.print(\"S\"); }\n    { System.out.print(\"I\"); }\n    A() { System.out.print(\"C\"); }\n}")
    n = r.randint(2, 3)
    code = prog(pre, "new A();\n" * n + 'System.out.println();')
    return out(code, extra=["S" + "IC" * (n + 1), "SIC" * n, "IC" * n + "S", "S" + "CI" * n, "S" + "IC" * (n - 1), "SC" * n, "IC" * n], why="Statik blok sinif yüklənəndə bir dəfə, nümunə bloku isə hər obyekt yaradılanda konstruktordan əvvəl işləyir.")


def a_ctor_chain(r):
    pre = ('class A {\n    A() { System.out.print("A"); }\n    A(int x) { this(); System.out.print("a" + x); }\n}\n\n'
           'class B extends A {\n    B() { super(5); System.out.print("B"); }\n    B(int x) { System.out.print("b" + x); }\n}')
    k = r.randint(0, 1)
    body = ['new B();\nSystem.out.println();', 'new B(3);\nSystem.out.println();'][k]
    return out(prog(pre, body), why="Konstruktor açıq super(...) çağırmırsa, valideynin parametrsiz konstruktoru avtomatik çağırılır.")


def a_interface(r):
    a = r.randint(2, 9)
    pre = (f"interface Shape {{\n    double area();\n    default String describe() {{ return \"S\" + (int) area(); }}\n}}\n\n"
           f"class Sq implements Shape {{\n    int s;\n    Sq(int s) {{ this.s = s; }}\n    public double area() {{ return s * s; }}\n}}\n\n"
           f"class Ci implements Shape {{\n    public double area() {{ return 3.5; }}\n    public String describe() {{ return \"C\"; }}\n}}")
    code = prog(pre, f"Shape[] a = {{new Sq({a}), new Ci()}};\nString s = \"\";\nfor (Shape x : a) s += x.describe();\n{P}(s);")
    return out(code)


def a_recursion(r):
    n = r.randint(1000, 99999)
    k = r.randint(0, 1)
    if k == 0:
        code = main(f"{P}(f({n}));", "static int f(int n) {\n    return n == 0 ? 0 : n % 10 + f(n / 10);\n}")
    else:
        m = r.randint(5, 9)
        code = main(f"{P}(f({m}));", "static int f(int n) {\n    if (n <= 1) return n;\n    return f(n - 1) + f(n - 2);\n}")
    return out(code)


def a_pass_ref(r):
    a = r.randint(1, 9)
    members = "static void change(int[] arr, int x, StringBuilder sb, String s) {\n    arr[0] = 99;\n    x = 99;\n    sb.append(\"!\");\n    s = s + \"!\";\n}"
    code = main(f'int[] arr = {{{a}}};\nint x = {a};\nStringBuilder sb = new StringBuilder("a");\nString s = "a";\nchange(arr, x, sb, s);\n{P}(arr[0] + " " + x + " " + sb + " " + s);', members)
    return out(code, extra=[f"99 99 a! a!", f"{a} {a} a a", f"99 {a} a a", f"99 99 a a", f"{a} {a} a! a"],
               why="Java dəyərlə ötürür: obyektə istinad kopyalanır, ona görə obyektin içi dəyişə bilər, dəyişənin özü isə yox.")


def a_streams(r):
    xs = r.sample(range(1, 20), 6)
    m = r.choice([2, 3])
    code = prog("import java.util.*;\nimport java.util.stream.*;",
                f"List<Integer> a = List.of({', '.join(map(str, xs))});\nint s = a.stream().filter(x -> x % {m} == 0).mapToInt(x -> x * x).sum();\n"
                f"long c = a.stream().map(x -> x % 5).distinct().count();\n{P}(s + \" \" + c);")
    return out(code)


def a_generic_max(r):
    ws = r.sample(["kiwi", "apple", "fig", "banana", "plum", "cherry", "date"], 4)
    lst = ', '.join(chr(34) + w + chr(34) for w in ws)
    mk = lambda cmp: prog("import java.util.*;", f"List<String> a = new ArrayList<>(List.of({lst}));\na.sort({cmp});\n{P}(a.get(0) + \" \" + a.get(a.size() - 1));")
    code = mk("Comparator.comparing(String::length).thenComparing(Comparator.reverseOrder())")
    muts = [mk("Comparator.comparing(String::length)"), mk("Comparator.naturalOrder()"), mk("Comparator.reverseOrder()"),
            mk("Comparator.comparing(String::length).reversed()"), mk("Comparator.comparing(String::length).thenComparing(Comparator.naturalOrder())")]
    return out(code, muts)


def a_integer_cache(r):
    a = r.choice([100, 127, 128, 1000])
    code = main(f"Integer x = {a}, y = {a};\n{P}((x == y) + \" \" + x.equals(y));")
    return out(code, extra=["true true", "false true", "true false", "false false", "true", "false"],
               why="Integer -128..127 aralığında keşlənir; bu aralıqdan kənarda == fərqli obyektləri müqayisə edir.")


def a_bits(r):
    a, b = r.randint(5, 60), r.randint(1, 15)
    op = r.choice(["&", "|", "^", "<<", ">>", ">>>"])
    if op in ("<<", ">>", ">>>"):
        b = r.randint(1, 3)
    if op == ">>>":
        a = -a
    return out(main(f"{P}({a} {op} {b});"))


def af_num(r):
    t = r.randint(2, 6)
    code = main(f"{P}(f(___) % 7);", "static int f(int n) {\n    return n <= 1 ? 1 : n * f(n - 1);\n}")
    return fill(code, [str(t)] + [str(x) for x in range(0, 9) if x != t][:4], space=[str(x) for x in range(0, 12) if x != t],
                ask="Proqramın çıxışı «{out}» olması üçün ___ yerinə hansı tam ədəd yazılmalıdır?")


def af_keyword(r):
    pre = ("class Base {\n    String who() { return \"Base\"; }\n}\n\nclass Child extends Base {\n    String who() { return \"Child+\" + ___.who(); }\n}")
    code = prog(pre, f"{P}(new Child().who());")
    return fill(code, ["super", "this", "Base", "parent", "base"])


BEGIN_C = [("arith", b_arith), ("double", b_double), ("concat", b_concat), ("incr", b_incr), ("str", b_string), ("loop", b_loop),
           ("cast", b_cast), ("char", b_char), ("if", b_if), ("switch", b_switch), ("fop", bf_op), ("fcmp", bf_cmp)]
BEGIN_O = [("arith", b_arith), ("loop", b_loop), ("num", bo_num), ("while", bo_while), ("arr", b_array), ("incr", b_incr)]
MID_C = [("al", m_arraylist), ("sb", m_sb), ("ovl", m_overload), ("poly", m_poly), ("static", m_static), ("exc", m_exception),
         ("map", m_hashmap), ("short", m_ternary_short), ("str", m_strings), ("fm", mf_method)]
MID_O = [("map", m_hashmap), ("nest", m_nested), ("2d", m_2d), ("sb", mo_sb), ("static", m_static), ("al", m_arraylist), ("col", mo_collatz), ("vow", mo_vowels), ("ev", mo_evens)]
ADV_C = [("rec", a_recursion), ("stream", a_streams), ("bits", a_bits), ("fnum", af_num), ("ovf", a_overflow), ("fin", a_finally_return), ("sinit", a_static_init), ("ctor", a_ctor_chain), ("ref", a_pass_ref),
         ("cache", a_integer_cache), ("fkw", af_keyword), ("cmp", a_generic_max), ("iface", a_interface)]
ADV_O = [("rec", a_recursion), ("stream", a_streams), ("iface", a_interface), ("bits", a_bits), ("fnum", af_num), ("fin", a_finally_return),
         ("ctor", a_ctor_chain), ("sinit", a_static_init)]

K_BEGIN = mcqs([
    ("Java proqramının icrası hansı metoddan başlayır?", "public static void main(String[] args)", ["public void start()", "static int main()", "void run(String args)", "public main()"]),
    ("Java-da tam ədəd üçün əsas primitiv tip hansıdır?", "int", ["Integer", "number", "integer", "num"]),
    ("Java mənbə faylı (.java) nəyə kompilyasiya olunur?", "bayt-koda (.class)", ["birbaşa maşın koduna (.exe)", "JavaScript koduna", "HTML faylına", ".jar mətninə"]),
    ("Hansı tip true/false saxlayır?", "boolean", ["bool", "Bit", "logic", "byte"]),
    ("Sətir (mətn) üçün Java-da hansı sinif istifadə olunur?", "String", ["string", "Text", "char[] sinfi", "Str"]),
    ("Massivin uzunluğu necə alınır?", "arr.length", ["arr.length()", "arr.size()", "len(arr)", "arr.count"]),
    ("Java-da hər əmr adətən hansı simvolla bitir?", ";", [":", ".", ",", "heç bir simvolla"]),
    ("Hansı açar söz sinifdən obyekt yaradır?", "new", ["create", "make", "object", "class"]),
    ("char tipinin dəyəri hansı dırnaqlarla yazılır?", "tək dırnaq: 'a'", ["cüt dırnaq: \"a\"", "dırnaqsız: a", "backtick: `a`", "mötərizə: (a)"]),
    ("Java-da sabit (dəyişməyən) dəyişən hansı açar sözlə elan olunur?", "final", ["const", "static", "let", "fixed"]),
    ("double tipli dəyişənin defolt (sahə kimi) dəyəri nədir?", "0.0", ["null", "0", "undefined", "NaN"]),
    ("Hansı əmr ekrana yazıb yeni sətrə keçir?", "System.out.println()", ["System.out.print()", "console.log()", "print()", "System.println()"]),
    ("JVM nədir?", "Java bayt-kodunu icra edən virtual maşın", ["Java kompilyatoru", "Java-da yazılmış verilənlər bazası", "Java proqramlarının redaktoru", "Java-nın test kitabxanası"]),
    ("Hansı dövr şərti sonda yoxlayır?", "do-while", ["while", "for", "for-each", "switch"]),
])
K_MID = mcqs([
    ("Java-da sinif neçə sinifdən birbaşa miras ala bilər (extends)?", "bir", ["iki", "istənilən sayda", "heç birindən", "üç"]),
    ("Sinif neçə interfeysi implement edə bilər?", "istənilən sayda", ["yalnız bir", "ən çox iki", "heç birini", "yalnız abstrakt siniflər"]),
    ("private sahəyə harada birbaşa müraciət etmək olar?", "yalnız həmin sinfin içində", ["eyni paketdəki istənilən sinifdə", "alt siniflərdə", "hər yerdə", "yalnız main metodunda"]),
    ("ArrayList ilə massiv (array) arasındakı əsas fərq nədir?", "ArrayList-in ölçüsü dinamik dəyişir", ["massiv obyekt saxlaya bilməz", "ArrayList primitiv int saxlayır", "massivin ölçüsü avtomatik artır", "fərq yoxdur"]),
    ("Metodun eyni adla, fərqli parametrlərlə təkrar təyin olunması necə adlanır?", "overloading", ["overriding", "inheritance", "encapsulation", "casting"]),
    ("Alt sinifdə valideyn metodunun eyni imza ilə yenidən yazılması necə adlanır?", "overriding", ["overloading", "shadowing", "boxing", "hiding fields"]),
    ("Checked exception-ı metod necə idarə etməlidir?", "try-catch ilə tutmalı və ya throws ilə elan etməlidir", ["heç nə etməyə ehtiyac yoxdur", "yalnız finally yazmalıdır", "System.exit çağırmalıdır", "main-də tutulmalıdır"]),
    ("Hansı kolleksiya təkrarlanan elementlərə icazə vermir?", "HashSet", ["ArrayList", "LinkedList", "Vector", "Stack"]),
    ("Hansı açar söz alt sinfin metodu override etməsini qadağan edir?", "final", ["static", "private", "abstract", "sealed-only"]),
    ("abstract sinif haqqında hansı doğrudur?", "ondan birbaşa obyekt yaratmaq olmaz", ["bütün metodları abstrakt olmalıdır", "konstruktoru ola bilməz", "sahələri ola bilməz", "interface ilə eynidir"]),
    ("this açar sözü nəyə istinad edir?", "cari obyektə", ["valideyn sinfə", "statik sahələrə", "main metoduna", "sinfin özünə (obyektə yox)"]),
    ("Autoboxing nədir?", "primitiv tipin avtomatik uyğun sarğı (wrapper) sinfinə çevrilməsi", ["obyektin avtomatik silinməsi", "massivin genişlənməsi", "sinfin avtomatik yaradılması", "kodun paketlənməsi"]),
])
K_ADV = mcqs([
    ("Java-da istifadə olunmayan obyektlərin yaddaşını kim azad edir?", "Garbage Collector", ["proqramçı delete ilə", "kompilyator", "əməliyyat sistemi dərhal", "finalize metodu məcburi olaraq"]),
    ("HashMap-də iki fərqli açarın hashCode-u eyni olarsa nə baş verir?", "toqquşma olur, açarlar eyni səbət daxilində equals ilə ayrılır", ["ikinci açar birincini silir", "xəta atılır", "map avtomatik ölçüsünü ikiqat artırır və ikincini atır", "açarlar birləşdirilir"]),
    ("equals metodunu override edən sinif başqa hansı metodu da override etməlidir?", "hashCode()", ["toString()", "compareTo()", "clone()", "finalize()"]),
    ("synchronized açar sözü nəyi təmin edir?", "eyni anda yalnız bir thread-in həmin blokdan/metoddan istifadəsini", ["metodun daha sürətli işləməsini", "dəyişənin dəyişməzliyini", "metodun asinxron işləməsini", "yaddaşın avtomatik təmizlənməsini"]),
    ("volatile açar sözü nəyi təmin edir?", "dəyişənin dəyişikliklərinin bütün thread-lərə görünməsini", ["atomar artırmanı (x++)", "dəyişənin sabit olmasını", "dəyişənin silinməməsini", "thread-lərin sıralanmasını"]),
    ("Generics-də type erasure nə deməkdir?", "tip parametrləri kompilyasiyadan sonra silinir və bayt-kodda olmur", ["tiplər icra zamanı yoxlanılır", "generic siniflər yaddaşdan silinir", "primitiv tiplər istifadə olunur", "Object tipi qadağan olunur"]),
    ("String obyektləri niyə dəyişməzdir (immutable)?", "təhlükəsizlik, keşləmə və thread-təhlükəsizliyi üçün", ["yaddaşa qənaət etmədikləri üçün", "dəyişmək texniki cəhətdən mümkün olmadığı üçün", "yalnız ASCII saxladıqları üçün", "final sahələri olmadığı üçün"]),
    ("Optional<T> sinfinin əsas məqsədi nədir?", "dəyərin olmaya biləcəyini açıq ifadə edib null xətalarını azaltmaq", ["kolleksiyaları sıralamaq", "thread-ləri idarə etmək", "istisnaları tutmaq", "primitivləri sarımaq"]),
    ("try-with-resources konstruksiyası hansı interfeysi implement edən resursları avtomatik bağlayır?", "AutoCloseable", ["Runnable", "Serializable", "Comparable", "Iterable"]),
    ("Stream API-də ara (intermediate) əməliyyat hansıdır?", "filter()", ["collect()", "forEach()", "count()", "reduce()"]),
])
BEGIN_C += K_BEGIN
MID_C += K_MID
ADV_C += K_ADV
LEVELS = {"beginner": (BEGIN_C, BEGIN_O), "intermediate": (MID_C, MID_O), "advanced": (ADV_C, ADV_O)}


# ======================= 2-ci dəst: əlavə şablonlar və bilik sualları =======================
def m2_split(r):
    s = r.choice(["a-b-c-d", "10,20,30,40", "x::y::z", "bir iki uc"])
    sep = {"a-b-c-d": "-", "10,20,30,40": ",", "x::y::z": "::", "bir iki uc": " "}[s]
    k = r.randint(0, 1)
    body = (f'String[] p = "{s}".split("{sep}");\n{P}(p.length + " " + p[p.length - 1]);' if k == 0 else
            f'String[] p = "{s}".split("{sep}");\n{P}(String.join("+", p));')
    return out(main(body))


def m2_arrays(r):
    xs = r.sample(range(1, 50), 6)
    k = r.randint(0, 1)
    if k == 0:
        i = r.randint(0, 5)
        code = prog("import java.util.*;", f"int[] a = {{{', '.join(map(str, xs))}}};\nArrays.sort(a);\n{P}(a[{i}] + \" \" + a[a.length - 1 - {i}]);")
    else:
        code = prog("import java.util.*;", f"int[] a = {{{', '.join(map(str, xs))}}};\nint[] b = Arrays.copyOfRange(a, 1, 4);\nb[0] = 0;\n{P}(Arrays.toString(b) + \" \" + a[1]);")
    return out(code)


def m2_grade(r):
    s = r.randint(30, 100)
    body = (f'int s = {s};\nString g = s >= 90 ? "A" : s >= 75 ? "B" : s >= 60 ? "C" : "F";\n'
            f'int bonus = (s % 10 >= 5) ? 1 : 0;\n{P}(g + bonus);')
    return out(main(body), extra=["A0", "A1", "B0", "B1", "C0", "C1", "F0", "F1"])


def m2_reverse(r):
    n = r.randint(1000, 99999)
    body = f"int n = {n}, rev = 0;\nwhile (n > 0) {{\n    rev = rev * 10 + n % 10;\n    n /= 10;\n}}\n{P}(rev % 1000);"
    return out(main(body))


def m2_dowhile(r):
    a = r.randint(10, 40)
    body = f"int x = {a}, c = 0;\ndo {{\n    x -= 7;\n    c++;\n}} while (x > 0);\n{P}(c + \" \" + x);"
    return out(main(body), why="do-while əvvəl bloku icra edir, sonra şərti yoxlayır.")


def a2_deque(r):
    ops = []
    for _ in range(r.randint(5, 7)):
        ops.append(r.choice(["push", "push", "pop", "offer"]))
    body = "Deque<Integer> d = new ArrayDeque<>();\nint s = 0;\n"
    v = r.randint(1, 5)
    for i, o in enumerate(ops):
        if o == "push":
            body += f"d.push({v + i});\n"
        elif o == "offer":
            body += f"d.offerLast({v + i * 2});\n"
        else:
            body += "if (!d.isEmpty()) s += d.pop();\n"
    body += f'{P}(s + " " + d.size() + " " + (d.isEmpty() ? 0 : d.peekFirst()));'
    return out(prog("import java.util.*;", body), why="push/pop yığının (stack) əvvəlində, offerLast isə sonunda işləyir.")


def a2_set(r):
    a = r.sample(range(1, 12), 6)
    b = r.sample(range(1, 12), 6)
    op = r.choice(["retainAll", "removeAll", "addAll"])
    body = (f"Set<Integer> x = new TreeSet<>(List.of({', '.join(map(str, a))}));\nSet<Integer> y = new TreeSet<>(List.of({', '.join(map(str, b))}));\n"
            f"x.{op}(y);\nint s = 0;\nfor (int v : x) s += v;\n{P}(x.size() * 100 + s);")
    return out(prog("import java.util.*;", body))


def a2_str_switch(r):
    w = r.choice(["alma", "armud", "nar", "heyva", "gilas"])
    body = (f'String w = "{w}";\nint v = switch (w.length()) {{\n    case 3 -> 10;\n    case 4 -> 20;\n    case 5 -> {{\n        int t = w.charAt(0) - \'a\';\n        yield t;\n    }}\n    default -> -1;\n}};\n{P}(v);')
    return out(main(body), why="switch ifadəsi (->) fall-through etmir; blokda dəyər yield ilə qaytarılır.")


K2_BEGIN = mcqs([
    ("Java-da tək sətirlik şərh necə yazılır?", "// şərh", ["# şərh", "<!-- şərh -->", "-- şərh", "; şərh"]),
    ("Hansı tip ən böyük tam ədədləri saxlaya bilir?", "long", ["int", "short", "byte", "char"]),
    ("Math.max(3, 7) nəyə bərabərdir?", "7", ["3", "10", "3.7", "true"]),
    ("Sətirlərin məzmununu müqayisə etmək üçün hansı metod istifadə olunur?", "equals()", ["==", "compare()", "same()", "match()"]),
    ("Hansı operator «və ya» məntiqi əməliyyatıdır?", "||", ["&&", "or", "|=", "!"]),
    ("int x = 10 / 4; ifadəsindən sonra x nəyə bərabərdir?", "2", ["2.5", "3", "2.0", "xəta verir"]),
    ("Massiv necə elan olunur?", "int[] a = new int[5];", ["int a = new int(5);", "array<int> a(5);", "int a[] = int[5];", "int a = {5};"]),
    ("Hansı açar söz metodun heç nə qaytarmadığını göstərir?", "void", ["null", "empty", "none", "static"]),
    ("Scanner sinfi ilə klaviaturadan tam ədəd oxuyan metod hansıdır?", "nextInt()", ["readInt()", "getInt()", "scanInt()", "inputInt()"]),
    ("Math.sqrt(16) nəyi qaytarır?", "4.0", ["4", "16", "8.0", "2.0"]),
], tid="k2")
K2_MID = mcqs([
    ("protected üzvə haradan müraciət etmək olar?", "eyni paketdən və alt siniflərdən", ["yalnız həmin sinifdən", "yalnız eyni paketdən", "hər yerdən", "yalnız alt siniflərdən, paketdən yox"]),
    ("Interfeysdəki metodlar defolt olaraq hansı giriş səviyyəsinə malikdir?", "public", ["private", "protected", "package-private", "static"]),
    ("LinkedList ilə ArrayList arasındakı əsas fərq nədir?", "LinkedList elementləri əlaqəli düyünlərdə saxlayır, ArrayList isə massivdə", ["fərq yoxdur", "ArrayList təkrarlara icazə vermir", "LinkedList indekslə müraciəti dəstəkləmir", "ArrayList yalnız int saxlayır"]),
    ("HashMap-də açarların sırası haqqında hansı doğrudur?", "sıra təmin edilmir", ["əlavə olunma sırası saxlanılır", "açarlar həmişə artan sırada olur", "açarlar azalan sırada olur", "sıra dəyərlərə görə olur"]),
    ("Əlavə olunma sırasını saxlayan Map hansıdır?", "LinkedHashMap", ["HashMap", "TreeMap", "Hashtable", "EnumMap"]),
    ("Açarları sıralanmış saxlayan Map hansıdır?", "TreeMap", ["HashMap", "LinkedHashMap", "WeakHashMap", "IdentityHashMap"]),
    ("throw ilə throws arasındakı fərq nədir?", "throw istisna atır, throws isə metodun ata biləcəyi istisnaları elan edir", ["fərq yoxdur", "throws istisna atır", "throw metodun imzasında yazılır", "throws istisnanı tutur"]),
    ("instanceof operatoru nəyi yoxlayır?", "obyektin müəyyən tipə (sinfə və ya interfeysə) aid olmasını", ["iki obyektin bərabərliyini", "dəyişənin null olmasını", "sinfin abstrakt olmasını", "metodun mövcudluğunu"]),
    ("enum nə üçün istifadə olunur?", "sabit adlı qiymətlər dəstini təyin etmək üçün", ["dəyişən sayda arqument üçün", "istisnaları tutmaq üçün", "massiv yaratmaq üçün", "paket idxal etmək üçün"]),
    ("Varargs parametri necə yazılır?", "void f(int... nums)", ["void f(int[]... nums)", "void f(*nums)", "void f(int nums...)", "void f(...int nums)"]),
], tid="k2")
K2_ADV = mcqs([
    ("ConcurrentHashMap-in HashMap-dən əsas üstünlüyü nədir?", "çoxsaylı thread-lərin təhlükəsiz eyni vaxtda istifadəsi", ["açarları sıralayır", "null açarları qəbul edir", "daha az yaddaş tutur", "yalnız oxumaq üçündür"]),
    ("ExecutorService nə üçün istifadə olunur?", "thread hovuzu vasitəsilə tapşırıqları idarə etmək üçün", ["faylları oxumaq üçün", "istisnaları idarə etmək üçün", "verilənlər bazasına qoşulmaq üçün", "obyektləri seriallaşdırmaq üçün"]),
    ("CompletableFuture nəyi təmin edir?", "asinxron hesablamaları zəncirləmə və birləşdirmə imkanı", ["sinxron metod çağırışını", "obyektin klonlanmasını", "yaddaşın təmizlənməsini", "sinfin yüklənməsini"]),
    ("record (Java 16+) haqqında hansı doğrudur?", "dəyişməz verilənlər daşıyıcısıdır; konstruktor, equals, hashCode və toString avtomatik yaradılır", ["miras ala və verə bilən adi sinifdir", "yalnız statik sahələri ola bilər", "interfeys növüdür", "abstrakt sinifdir"]),
    ("sealed sinif nə üçündür?", "hansı siniflərin ondan miras ala biləcəyini məhdudlaşdırmaq üçün", ["sinfi dəyişməz etmək üçün", "sinfi gizlətmək üçün", "sinfi statik etmək üçün", "sinfi serializasiya etmək üçün"]),
    ("Reflection API nə imkan verir?", "icra zamanı siniflər, metodlar və sahələr haqqında məlumat almaq və onları çağırmaq", ["kodu kompilyasiya etmək", "yaddaşı əl ilə azad etmək", "thread-ləri dayandırmaq", "şəbəkə sorğusu göndərmək"]),
    ("Deadlock nədir?", "iki və ya daha çox thread-in bir-birinin tutduğu resursu sonsuz gözləməsi", ["thread-in çox sürətli işləməsi", "yaddaşın dolması", "istisnanın tutulmaması", "sonsuz rekursiya"]),
    ("Java Memory Model-də happens-before münasibəti nəyi müəyyən edir?", "bir thread-in yazdığının digərinə görünmə qaydalarını", ["metodların çağırılma sırasını kompilyasiyada", "sinif yüklənmə sırasını", "obyektlərin silinmə sırasını", "paketlərin idxal sırasını"]),
], tid="k2")
LEVELS2 = {"beginner": (BEGIN_C + K2_BEGIN, BEGIN_O),
           "intermediate": (MID_C + [("split", m2_split), ("arr", m2_arrays), ("grade", m2_grade), ("rev", m2_reverse), ("dw", m2_dowhile)] + K2_MID,
                            MID_O + [("split", m2_split), ("rev", m2_reverse)]),
           "advanced": (ADV_C + [("dq", a2_deque), ("set", a2_set)] + K2_ADV, ADV_O + [("dq", a2_deque), ("set", a2_set), ("sw", a2_str_switch)])}
