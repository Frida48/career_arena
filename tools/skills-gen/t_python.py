"""Python: kod şablonları (çıxış real icra ilə alınır) və bilik sualları."""
from skcore import Bad, mcqs, opens

L = "python"
NAMES = ["Ali", "Leyla", "Murad", "Aysel", "Kamran", "Nigar", "Elvin", "Sevda"]
WORDS = ["python", "kitab", "dunya", "proqram", "alma", "istanbul", "kompyuter", "baki", "masa", "telefon"]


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
    a, b = r.randint(7, 40), r.randint(2, 9)
    op = r.choice(["//", "%", "**" if b <= 4 and a <= 12 else "//"])
    c = r.randint(1, 9)
    code = f"a = {a}\nb = {b}\nprint(a {op} b + {c})"
    muts = [f"a = {a}\nb = {b}\nprint(a {o} b + {c})" for o in ["//", "%", "/", "*", "-"] if o != op]
    muts.append(f"a = {a}\nb = {b}\nprint(a {op} (b + {c}))")
    return out(code, muts, why=f"«{op}» əməli «+» əməlindən əvvəl yerinə yetirilir.")


def b_div(r):
    a, b = r.randint(10, 50), r.choice([2, 4, 5, 8])
    code = f"x = {a} / {b}\ny = {a} // {b}\nprint(x, y)"
    muts = [f"print({a} // {b}, {a} // {b})", f"print({a} / {b}, {a} / {b})", f"print({a} % {b}, {a} // {b})", f"print(int({a} / {b}), {a} // {b} + 1)"]
    return out(code, muts, why="«/» həmişə float, «//» isə tam bölmə nəticəsi verir.")


def b_str_slice(r):
    w = r.choice(WORDS)
    i, j = sorted(r.sample(range(0, len(w) + 1), 2))
    if j - i < 2:
        raise Bad
    code = f's = "{w}"\nprint(s[{i}:{j}])'
    muts = [f's = "{w}"\nprint(s[{i}:{j + 1}])', f's = "{w}"\nprint(s[{i + 1}:{j}])', f's = "{w}"\nprint(s[{i - 1 if i else i + 1}:{j}])',
            f's = "{w}"\nprint(s[{i}:{j - 1}])', f's = "{w}"\nprint(s[{i + 1}:{j + 1}])']
    return out(code, muts, why="Kəsikdə başlanğıc indeks daxildir, son indeks daxil deyil.")


def b_str_ops(r):
    w = r.choice(WORDS)
    n = r.randint(2, 3)
    kind = r.randint(0, 3)
    if kind == 0:
        code = f's = "{w}"\nprint(len(s) * {n})'
        muts = [f'print(len("{w}") + {n})', f'print(len("{w}") * {n} + 1)', f'print(len("{w}") - 1)']
    elif kind == 1:
        code = f's = "{w[:3]}"\nprint(s * {n})'
        muts = [f'print("{w[:3]}" * {n + 1})', f'print("{w[:2]}" * {n})', f'print("{w[:3]}" + "{n}")', f'print("{w[:3]}" * {n - 1})']
    elif kind == 2:
        code = f's = "{w}"\nprint(s[-1] + s[0])'
        muts = [f'print("{w}"[0] + "{w}"[-1])', f'print("{w}"[-2] + "{w}"[0])', f'print("{w}"[-1] + "{w}"[1])', f'print("{w}"[1] + "{w}"[-2])']
    else:
        code = f's = "{w}"\nprint(s.upper()[:{n}])'
        muts = [f'print("{w}"[:{n}])', f'print("{w}".upper()[:{n + 1}])', f'print("{w}".upper()[1:{n + 1}])', f'print("{w}".capitalize()[:{n}])']
    return out(code, muts)


def b_loop_sum(r):
    a, b, st = r.randint(0, 3), r.randint(6, 12), r.choice([1, 2, 3])
    code = f"t = 0\nfor i in range({a}, {b}, {st}):\n    t += i\nprint(t)"
    muts = [f"t = 0\nfor i in range({a}, {b + 1}, {st}):\n    t += i\nprint(t)", f"t = 0\nfor i in range({a + 1}, {b}, {st}):\n    t += i\nprint(t)",
            f"t = 0\nfor i in range({a}, {b - 1}, {st}):\n    t += i\nprint(t)", f"t = 0\nfor i in range({a}, {b}, {st}):\n    t += 1\nprint(t)"]
    return out(code, muts, why=f"range({a}, {b}, {st}) {b} ədədini daxil etmir.")


def b_loop_count(r):
    n = r.randint(3, 6)
    s = r.choice(["*", "#", "ab", "x"])
    code = f'res = ""\nfor i in range({n}):\n    res += "{s}"\nprint(len(res))'
    muts = [f'print({n})', f'print({n + 1} * {len(s)})', f'print(({n} - 1) * {len(s)})']
    return out(code, muts)


def b_if(r):
    x = r.randint(-5, 25)
    a, b = sorted(r.sample(range(0, 20), 2))
    code = f'x = {x}\nif x > {b}:\n    print("A")\nelif x > {a}:\n    print("B")\nelif x == {a}:\n    print("C")\nelse:\n    print("D")'
    return out(code, extra=["A", "B", "C", "D", "AB", "BC"], why="if/elif zəncirində yalnız ilk doğru şərtin bloku işləyir.")


def b_bool(r):
    a, b = r.randint(1, 9), r.randint(1, 9)
    ops = r.sample(["and", "or"], 1)[0]
    code = f"a = {a}\nb = {b}\nprint(a > b {ops} a != b, not a == b)"
    return out(code, extra=["True True", "False False", "True False", "False True", "1 0", "True"],
               why="Müqayisə operatorları True/False qaytarır.")


def b_list_index(r):
    xs = r.sample(range(1, 30), 5)
    i, j = r.randint(-5, 4), r.randint(0, 4)
    code = f"nums = {xs}\nprint(nums[{i}] + nums[{j}])"
    muts = [f"nums = {xs}\nprint(nums[{i + 1 if i < 4 else i - 1}] + nums[{j}])", f"nums = {xs}\nprint(nums[{i}] + nums[{(j + 1) % 5}])",
            f"nums = {xs}\nprint(nums[{i}] + nums[{j - 1}])"]
    return out(code, muts, why="Mənfi indeks siyahının sonundan sayılır: -1 son elementdir.")


def b_list_methods(r):
    xs = r.sample(range(1, 20), 4)
    v = r.randint(20, 40)
    kind = r.randint(0, 2)
    if kind == 0:
        code = f"a = {xs}\na.append({v})\na.pop(0)\nprint(len(a), a[0])"
        muts = [f"a = {xs}\na.append({v})\nprint(len(a), a[0])", f"a = {xs}\na.append({v})\na.pop()\nprint(len(a), a[0])", f"a = {xs}\na.pop(0)\nprint(len(a), a[0])"]
    elif kind == 1:
        code = f"a = {xs}\na.insert(1, {v})\nprint(a[1], a[2])"
        muts = [f"a = {xs}\nprint(a[1], a[2])", f"a = {xs}\na.insert(2, {v})\nprint(a[1], a[2])", f"a = {xs}\na.insert(0, {v})\nprint(a[1], a[2])"]
    else:
        code = f"a = {xs}\na.sort()\nprint(a[0], a[-1])"
        muts = [f"a = {xs}\nprint(a[0], a[-1])", f"a = {xs}\na.sort(reverse=True)\nprint(a[0], a[-1])", f"a = sorted({xs})\nprint(a[1], a[-2])"]
    return out(code, muts)


def b_types(r):
    a, b = r.randint(1, 9), r.randint(1, 9)
    kind = r.randint(0, 3)
    if kind == 0:
        code = f'print("{a}" + "{b}")'
        extra = [str(a + b), f"{a} {b}", f"{a}+{b}", str(a * b)]
    elif kind == 1:
        code = f'print(int("{a}") + {b})'
        extra = [f"{a}{b}", f"{a} {b}", str(a * b), str(a + b + 1)]
    elif kind == 2:
        code = f'print("{a}" * {b if b < 5 else 3})'
        extra = [str(a * (b if b < 5 else 3)), f"{a} {b if b < 5 else 3}", f"{a}{a}", str(a + (b if b < 5 else 3))]
    else:
        code = f"print(type({a} / {b}).__name__)"
        extra = ["int", "str", "number", "double", "decimal"]
    return out(code, extra=extra)


def b_while(r):
    n = r.randint(20, 80)
    d = r.choice([2, 3])
    code = f"n = {n}\nk = 0\nwhile n > 1:\n    n = n // {d}\n    k += 1\nprint(k)"
    muts = [f"n = {n}\nk = 0\nwhile n > 0:\n    n = n // {d}\n    k += 1\nprint(k)", f"n = {n}\nk = 0\nwhile n >= 1:\n    n = n // {d}\n    k += 1\nprint(k + 1)"]
    return out(code, muts)


def b_fstring(r):
    nm = r.choice(NAMES)
    a = r.randint(10, 20)
    code = f'name = "{nm}"\nage = {a}\nprint(f"{{name}}:{{age + 1}}")'
    extra = [f"{nm}:{a}", f"name:age + 1", f"{{name}}:{{age + 1}}", f"{nm}:{a}1", f"{nm} {a + 1}"]
    return out(code, extra=extra)


def bf_op(r):
    a, b = r.randint(10, 30), r.randint(3, 7)
    ops = ["+", "-", "*", "//", "%"]
    op = r.choice(ops)
    code = f"a = {a}\nb = {b}\nprint(a ___ b)"
    cands = [op] + [o for o in ops if o != op]
    return fill(code, cands, why="Hər operatorla nəticəni hesablayın.")


def bf_range(r):
    n = r.randint(4, 9)
    code = f"total = 0\nfor i in range(___):\n    total += 1\nprint(total)"
    cands = [str(n), str(n - 1), str(n + 1), f"1, {n}", f"0, {n - 1}"]
    if cands[3] == cands[0]:
        raise Bad
    return fill(code, cands, space=[str(k) for k in range(0, 30) if k != n])


def bf_index(r):
    w = r.choice(WORDS)
    k = r.randrange(len(w))
    code = f's = "{w}"\nprint(s[___])'
    if w.count(w[k]) > 1:
        raise Bad
    other = [str(i) for i in range(-len(w), len(w)) if w[i] != w[k]]
    cands = [str(k)] + r.sample(other, 4)
    return fill(code, cands, space=[str(i) for i in range(0, len(w)) if i != k])


def bo_num(r):
    a, b, c = r.randint(2, 9), r.randint(2, 9), r.randint(2, 5)
    code = f"x = {a}\nx += {b}\nx *= {c}\nx -= {a}\nprint(x)"
    return out(code)


# ======================= ORTA =======================
def m_listcomp(r):
    n = r.randint(5, 9)
    m = r.choice([2, 3])
    code = f"res = [x * x for x in range({n}) if x % {m} == 0]\nprint(res)"
    muts = [f"print([x * x for x in range({n + 1}) if x % {m} == 0])", f"print([x * x for x in range(1, {n}) if x % {m} == 0])",
            f"print([x for x in range({n}) if x % {m} == 0])", f"print([x * x for x in range({n}) if x % {m} != 0])", f"print([x * 2 for x in range({n}) if x % {m} == 0])"]
    return out(code, muts)


def m_dict(r):
    w = r.choice(["banana", "mississippi", "abracadabra", "programming", "kakadu", "lallala"])
    code = f'd = {{}}\nfor ch in "{w}":\n    d[ch] = d.get(ch, 0) + 1\nprint(len(d), max(d.values()))'
    muts = [f'print(len("{w}"), max([1]))', f'd = {{}}\nfor ch in "{w}":\n    d[ch] = d.get(ch, 1) + 1\nprint(len(d), max(d.values()))',
            f'd = {{}}\nfor ch in "{w}":\n    d[ch] = 1\nprint(len(d), max(d.values()))']
    return out(code, muts, why="d.get(ch, 0) açar yoxdursa 0 qaytarır.")


def m_slice_step(r):
    xs = list(range(r.randint(0, 3), r.randint(10, 14)))
    a, st = r.randint(0, 3), r.choice([2, 3, -1, -2])
    code = f"a = list(range({xs[0]}, {xs[-1] + 1}))\nprint(a[{a}::{st}])"
    muts = [f"print(list(range({xs[0]}, {xs[-1] + 1}))[{a + 1}::{st}])", f"print(list(range({xs[0]}, {xs[-1] + 1}))[{a}::{-st}])",
            f"print(list(range({xs[0]}, {xs[-1] + 1}))[{a}:{st}])"]
    return out(code, muts)


def m_func_default(r):
    a, b = r.randint(2, 9), r.randint(2, 6)
    code = f"def f(x, y={b}, z=1):\n    return x * y + z\n\nprint(f({a}), f({a}, z={b}), f({a}, {a}))"
    muts = [f"print({a}*{b}+1, {a}*{b}+{b}, {a}*{a})", f"print({a}+{b}+1, {a}*{b}+{b}, {a}*{a}+1)", f"print({a}*{b}, {a}*{b}+{b}, {a}*{a}+1)"]
    return out(code, muts, why="Ad ilə ötürülən arqument (z=...) yalnız həmin parametri dəyişir.")


def m_strmethods(r):
    kind = r.randint(0, 3)
    if kind == 0:
        s = r.choice(["a-b-c-d", "10,20,30", "x y  z", "one::two::three"])
        sep = {"a-b-c-d": "-", "10,20,30": ",", "x y  z": " ", "one::two::three": "::"}[s]
        code = f's = "{s}"\nparts = s.split("{sep}")\nprint(len(parts), parts[-1])'
        muts = [f'print(len("{s}".split()), "{s}".split()[-1])', f'print(len("{s}".split("{sep}")) - 1, "{s}".split("{sep}")[-1])',
                f'print(len("{s}".split("{sep}")), "{s}".split("{sep}")[0])']
    elif kind == 1:
        w = r.choice(["banana", "assassin", "letter", "balloon", "committee"])
        ch = r.choice(sorted(set(w)))
        code = f's = "{w}"\nprint(s.count("{ch}"), s.find("{ch}"), s.rfind("{ch}"))'
        muts = [f's = "{w}"\nprint(s.count("{ch}"), s.find("{ch}") + 1, s.rfind("{ch}") + 1)', f's = "{w}"\nprint(s.count("{ch}") + 1, s.find("{ch}"), s.rfind("{ch}"))']
    elif kind == 2:
        ws = r.sample(WORDS, 3)
        sep = r.choice(["-", "", ", ", "+"])
        code = f'words = {ws}\nprint("{sep}".join(words).upper()[:7])'
        muts = [f'print("{sep}".join({ws})[:7])', f'print(" ".join({ws}).upper()[:7])', f'print("{sep}".join({ws}).upper()[:6])']
    else:
        w = r.choice(["hello world", "data science", "good morning", "open source"])
        a, b = r.choice([("o", "0"), ("e", "3"), ("a", "@"), (" ", "_")])
        code = f's = "{w}"\nt = s.replace("{a}", "{b}", 1)\nprint(t, s.count("{a}"))'
        muts = [f's = "{w}"\nprint(s.replace("{a}", "{b}"), s.count("{a}"))', f's = "{w}"\nprint(s.replace("{a}", "{b}", 1), s.count("{a}") - 1)', f's = "{w}"\nprint(s, s.count("{a}"))']
    return out(code, muts)


def m_sorted_key(r):
    ws = r.sample(["kiwi", "apple", "fig", "banana", "plum", "cherry", "date", "mango", "pear"], 5)
    k = r.randint(0, 2)
    if k == 0:
        code = f"w = {ws}\nprint(sorted(w, key=len)[:3])"
        muts = [f"print(sorted({ws})[:3])", f"print(sorted({ws}, key=len, reverse=True)[:3])", f"print({ws}[:3])"]
    elif k == 1:
        code = f"w = {ws}\nprint(sorted(w, key=lambda s: s[-1])[0])"
        muts = [f"print(sorted({ws})[0])", f"print(sorted({ws}, key=lambda s: s[-1])[-1])", f"print(sorted({ws}, key=lambda s: s[1])[0])"]
    else:
        code = f"w = {ws}\nprint(max(w, key=len), min(w))"
        muts = [f"print(max({ws}), min({ws}))", f"print(min({ws}, key=len), min({ws}))", f"print(max({ws}, key=len), max({ws}))"]
    return out(code, muts, why="sorted sabitdir: açarı eyni olan elementlər ilkin sırasını saxlayır.")


def m_sets(r):
    a = set(r.sample(range(1, 10), 5))
    b = set(r.sample(range(1, 10), 5))
    op = r.choice(["&", "|", "-", "^"])
    code = f"a = {sorted(a)}\nb = {sorted(b)}\nprint(sorted(set(a) {op} set(b)))"
    muts = [f"print(sorted(set({sorted(a)}) {o} set({sorted(b)})))" for o in ["&", "|", "-", "^"] if o != op] + [f"print(sorted(set({sorted(b)}) - set({sorted(a)})))"]
    return out(code, muts)


def m_break_continue(r):
    n = r.randint(8, 14)
    sk, st = r.choice([2, 3]), r.randint(5, n - 1)
    code = f"t = 0\nfor i in range(1, {n}):\n    if i % {sk} == 0:\n        continue\n    if i > {st}:\n        break\n    t += i\nprint(t)"
    muts = [f"t = 0\nfor i in range(1, {n}):\n    if i % {sk} == 0:\n        continue\n    if i >= {st}:\n        break\n    t += i\nprint(t)",
            f"t = 0\nfor i in range(1, {n}):\n    if i % {sk} == 0:\n        break\n    t += i\nprint(t)",
            f"t = 0\nfor i in range(1, {n}):\n    if i % {sk} == 0:\n        continue\n    t += i\nprint(t)"]
    return out(code, muts)


def m_enumerate_zip(r):
    a = r.sample(NAMES, 3)
    b = r.sample(range(50, 100), 3)
    st = r.choice([0, 1])
    code = f"names = {a}\nscores = {b}\nfor i, (n, s) in enumerate(zip(names, scores), {st}):\n    if s == max(scores):\n        print(i, n)"
    k = b.index(max(b))
    extra = [f"{k + 1 - st} {a[k]}", f"{k} {a[(k + 1) % 3]}", f"{k + st} {a[(k + 2) % 3]}", f"{k + st + 1} {a[k]}", f"{k + st} {max(b)}"]
    return out(code, extra=extra)


def m_unpack(r):
    a, b, c = r.sample(range(1, 20), 3)
    code = f"a, b, c = {a}, {b}, {c}\na, b = b, a + c\nc = a - b\nprint(a, b, c)"
    muts = [f"a, b, c = {a}, {b}, {c}\na = b\nb = a + c\nc = a - b\nprint(a, b, c)", f"a, b, c = {a}, {b}, {c}\nb, a = a + c, b\nc = b - a\nprint(a, b, c)"]
    return out(code, muts, why="a, b = b, a + c ifadəsində sağ tərəf əvvəlcə tam hesablanır.")


def m_try(r):
    d = r.choice([0, 2, 5])
    xs = r.sample(range(1, 9), 3)
    i = r.choice([1, 3, 5])
    code = (f"a = {xs}\ntry:\n    x = a[{i}] // {d}\n    print(\"ok\", x)\nexcept ZeroDivisionError:\n    print(\"zero\")\nexcept IndexError:\n    print(\"index\")\nfinally:\n    print(\"end\")")
    code2 = code
    return dict(kind="out", lang=L, code=code2, muts=[], extra=["zero end", "index end", "ok end", "end", "zero", "index", "ok"],
                ask="Proqram icra olunduqda ekranda çap olunan sətirlər ardıcıl olaraq hansıdır? (sətirlər boşluqla ayrılıb)",
                run=code.replace('print("ok", x)', 'print("ok", x, end=" ")').replace('print("zero")', 'print("zero", end=" ")').replace('print("index")', 'print("index", end=" ")'))


def m_nested(r):
    n = r.randint(3, 5)
    code = f"c = 0\nfor i in range({n}):\n    for j in range(i):\n        c += 1\nprint(c)"
    muts = [f"c = 0\nfor i in range({n}):\n    for j in range(i + 1):\n        c += 1\nprint(c)", f"print({n} * {n})", f"print({n} * ({n} - 1))"]
    return out(code, muts)


def m_str_format(r):
    v = r.choice([3.14159, 2.71828, 1.41421, 12.3456, 0.5678])
    d = r.choice([1, 2, 3])
    w = r.choice([6, 8])
    code = f'x = {v}\nprint(f"[{{x:{w}.{d}f}}]")'
    muts = [f'print(f"[{{{v}:.{d}f}}]")', f'print(f"[{{{v}:<{w}.{d}f}}]")', f'print(f"[{{{v}:{w}.{d + 1}f}}]")']
    return out(code, muts, why="«:8.2f» — 8 simvol enində, nöqtədən sonra 2 rəqəm, ədəd sağa düzlənir.")


def mf_method(r):
    w = r.choice(["Hello World", "python Code", "data SCIENCE", "Open Source"])
    meths = ["upper", "lower", "title", "swapcase", "capitalize"]
    m = r.choice(meths)
    code = f's = "{w}"\nprint(s.___())'
    cands = [m] + [x for x in meths if x != m]
    return fill(code, cands)


def mf_comp(r):
    n = r.randint(6, 10)
    conds = ["x % 2 == 0", "x % 3 == 0", "x > 4", "x % 2 == 1", "x < 3"]
    c = r.choice(conds)
    code = f"print(sum([x for x in range({n}) if ___]))"
    return fill(code, [c] + [x for x in conds if x != c])


def mo_dict_get(r):
    a, b = r.randint(1, 9), r.randint(10, 20)
    code = f'd = {{"a": {a}, "b": {b}}}\nd["c"] = d.get("c", 0) + d.get("a")\nd["a"] += 1\nprint(sum(d.values()))'
    return out(code)


# ======================= İRƏLİ =======================
def a_mutable_default(r):
    a, b = r.randint(1, 9), r.randint(1, 9)
    code = f"def add(x, items=[]):\n    items.append(x)\n    return items\n\nadd({a})\nprint(len(add({b})), add({a + b})[-2])"
    muts = [f"print(1, {a + b})", f"print(1, {b})", f"print(2, {a})", f"print(3, {b})"]
    return out(code, extra=[], muts=muts, why="Defolt siyahı funksiya təyin olunanda bir dəfə yaradılır və çağırışlar arasında paylaşılır.")


def a_closure(r):
    n = r.randint(3, 5)
    code = f"fs = [lambda x: x + i for i in range({n})]\nprint([f(10) for f in fs])"
    muts = [f"print([10 + i for i in range({n})])", f"print([10 + {n} for i in range({n})])", f"print([10 for i in range({n})])"]
    return out(code, muts, why="Lambda i dəyişənini çağırış anında oxuyur (gec bağlama); dövr bitəndə i son qiymətindədir.")


def a_closure_fix(r):
    n = r.randint(3, 5)
    code = f"fs = [lambda x, i=i: x * i for i in range({n})]\nprint(sum(f(2) for f in fs))"
    muts = [f"print({n} * 2 * ({n} - 1))", f"print(sum(2 * ({n} - 1) for i in range({n})))", f"print(sum(2 * i for i in range(1, {n + 1})))"]
    return out(code, muts)


def a_generator(r):
    n = r.randint(4, 7)
    code = f"def gen(n):\n    for i in range(n):\n        if i % 2:\n            yield i * i\n\ng = gen({n})\nnext(g)\nprint(list(g))"
    muts = [f"print([i * i for i in range({n}) if i % 2])", f"print([i * i for i in range({n}) if i % 2 == 0][1:])", f"print([i for i in range({n}) if i % 2][1:])"]
    return out(code, muts, why="next(g) ilk dəyəri istehlak edir; list(g) yalnız qalanları alır.")


def a_decorator(r):
    a, k = r.randint(2, 9), r.randint(2, 4)
    code = (f"def twice(f):\n    def w(x):\n        return f(f(x))\n    return w\n\n@twice\ndef inc(x):\n    return x * {k} + 1\n\nprint(inc({a}))")
    muts = [f"print({a} * {k} + 1)", f"print(({a} * {k} + 1) * 2)", f"print(({a} + 1) * {k} * {k})"]
    return out(code, muts)


def a_args(r):
    xs = r.sample(range(1, 9), r.randint(2, 4))
    code = f"def f(a, *rest, k=1, **kw):\n    return a + sum(rest) * k + len(kw)\n\nprint(f({', '.join(map(str, xs))}, k=2, x=0, y=0))"
    muts = [f"print({xs[0]} + {sum(xs[1:])} * 2)", f"print({sum(xs)} * 2 + 2)", f"print({xs[0]} + {sum(xs[1:])} + 2)"]
    return out(code, muts, why="*rest artıq mövqe arqumentlərini, **kw isə adlı arqumentləri toplayır.")


def a_recursion(r):
    n = r.randint(4, 7)
    k = r.randint(0, 2)
    if k == 0:
        code = f"def f(n):\n    if n <= 1:\n        return 1\n    return f(n - 1) + f(n - 2)\n\nprint(f({n}))"
        muts = [f"def f(n):\n    if n <= 0:\n        return 1\n    return f(n - 1) + f(n - 2)\nprint(f({n}))", f"def f(n):\n    if n <= 1:\n        return n\n    return f(n - 1) + f(n - 2)\nprint(f({n}))"]
    elif k == 1:
        code = f"def f(n):\n    if n == 0:\n        return 0\n    return n % 10 + f(n // 10)\n\nprint(f({r.randint(1000, 99999)}))"
        muts = []
    else:
        code = f"def f(s):\n    if len(s) <= 1:\n        return s\n    return f(s[1:]) + s[0]\n\nprint(f(\"{r.choice(WORDS)}\"))"
        muts = [code.replace("f(s[1:]) + s[0]", "s[0] + f(s[1:])"), code.replace("f(s[1:]) + s[0]", "f(s[1:])")]
    return out(code, muts)


def a_class(r):
    a, b = r.randint(2, 9), r.randint(2, 9)
    code = (f"class A:\n    def __init__(self):\n        self.v = {a}\n    def get(self):\n        return self.v\n\n"
            f"class B(A):\n    def __init__(self):\n        super().__init__()\n        self.v += {b}\n    def get(self):\n        return super().get() * 2\n\n"
            f"x = B()\nprint(x.get(), isinstance(x, A))")
    return out(code, extra=[f"{a * 2} True", f"{a + b} True", f"{(a + b) * 2} False", f"{a + b * 2} True", f"{a * 2 + b} True"])


def a_class_attr(r):
    a = r.randint(1, 5)
    code = (f"class C:\n    count = 0\n    def __init__(self):\n        C.count += 1\n        self.count = C.count * {a}\n\n"
            f"x = C()\ny = C()\nprint(x.count, y.count, C.count)")
    muts = [f"print({a}, {a}, 2)", f"print(1, 2, 2)", f"print({2 * a}, {2 * a}, 2)"]
    return out(code, muts)


def a_scope(r):
    a, b = r.randint(1, 9), r.randint(1, 9)
    code = (f"x = {a}\ndef outer():\n    x = {b}\n    def inner():\n        nonlocal x\n        x += 1\n        return x\n    inner()\n    return x\n\nprint(outer(), x)")
    muts = [f"print({b + 1}, {a + 1})", f"print({b}, {a})", f"print({a + 1}, {a})", f"print({b + 1}, {b + 1})"]
    return out(code, muts, why="nonlocal ən yaxın xarici funksiyanın dəyişənini dəyişir, qlobal x toxunulmaz qalır.")


def a_alias(r):
    xs = r.sample(range(1, 9), 3)
    k = r.randint(0, 2)
    if k == 0:
        code = f"a = {xs}\nb = a\nc = a[:]\nb.append(0)\nc.append(9)\nprint(len(a), len(b), len(c))"
        muts = [f"print(3, 4, 4)", f"print(4, 4, 5)", f"print(5, 5, 5)"]
    else:
        code = f"m = [[0] * 2] * 3\nm[0][1] = {xs[0]}\nprint(sum(sum(row) for row in m))"
        muts = [f"print({xs[0]})", f"print({xs[0] * 2})", f"print(0)"]
    return out(code, muts, why="b = a eyni obyektə istinaddır; a[:] və ya [[0]*2]*3 kimi hallarda obyektlərin paylaşılmasına diqqət edin.")


def a_dictcomp(r):
    ws = r.sample(WORDS, 4)
    code = f"w = {ws}\nd = {{x[0]: len(x) for x in w}}\nprint(len(d), sum(d.values()))"
    return out(code, why="Eyni açar təkrarlananda son dəyər saxlanılır.")


def a_map_filter(r):
    xs = r.sample(range(-9, 10), 6)
    code = f"xs = {xs}\nr = list(map(lambda v: v * v, filter(lambda v: v < 0, xs)))\nprint(sum(r), len(r))"
    return out(code)


def a_sort_tuple(r):
    data = [(r.choice(NAMES), r.randint(1, 4)) for _ in range(5)]
    if len(set(d[0] for d in data)) < 4:
        raise Bad
    code = f"d = {data}\nd.sort(key=lambda t: (-t[1], t[0]))\nprint(d[0][0], d[-1][0])"
    muts = [f"d = sorted({data})\nprint(d[0][0], d[-1][0])", f"d = sorted({data}, key=lambda t: (t[1], t[0]))\nprint(d[0][0], d[-1][0])",
            f"d = sorted({data}, key=lambda t: t[1], reverse=True)\nprint(d[0][0], d[-1][0])"]
    return out(code, muts)


def a_str_tricks(r):
    w = r.choice(["level", "racecar", "python", "abcba", "noon", "kayak", "hello"])
    code = f's = "{w}"\nprint(s[::-1] == s, s[::2], s[-2::-2])'
    return out(code)


def a_exceptions(r):
    a = r.randint(1, 5)
    code = (f"def f(x):\n    try:\n        return 10 // x\n    except ZeroDivisionError:\n        return -1\n    finally:\n        print(\"F\", end=\" \")\n\nprint(f(0) + f({a}))")
    return out(code, extra=[str(-1 + 10 // a), f"F {-1 + 10 // a}", f"F F {10 // a}", f"F {10 // a - 1} F", "F F -1"],
               why="finally bloku return-dən əvvəl hər halda işləyir.")


def af_slice(r):
    w = r.choice(["programming", "abcdefgh", "algorithm", "computer"])
    target = r.choice([w[::-1], w[::2], w[1::2], w[::3], w[-1::-2]])
    cands = ["::-1", "::2", "1::2", "::3", "-1::-2"]
    vals = {c: eval(f"w[{c}]") for c in cands}
    right = [c for c in cands if vals[c] == target][0]
    code = f's = "{w}"\nprint(s[___])'
    return fill(code, [right] + [c for c in cands if c != right])


def af_num(r):
    a = r.randint(2, 6)
    t = r.randint(2, 5)
    code = f"def f(n):\n    return 1 if n == 0 else n * f(n - 1)\n\nprint(f(___) // {a})"
    return fill(code, [str(t)] + [str(x) for x in range(0, 9) if x != t][:4], space=[str(x) for x in range(0, 12) if x != t],
                ask="Proqramın çıxışı «{out}» olması üçün ___ yerinə hansı tam ədəd yazılmalıdır?")


def ao_bits(r):
    a, b = r.randint(5, 30), r.randint(1, 15)
    op = r.choice(["&", "|", "^", "<<", ">>"])
    if op in ("<<", ">>"):
        b = r.randint(1, 3)
    return out(f"print({a} {op} {b})", why="Bit əməliyyatı ədədlərin ikilik yazılışı üzərində aparılır.")


BEGIN_C = [("arith", b_arith), ("div", b_div), ("slice", b_str_slice), ("strops", b_str_ops), ("sum", b_loop_sum),
           ("if", b_if), ("bool", b_bool), ("idx", b_list_index), ("lm", b_list_methods), ("types", b_types),
           ("while", b_while), ("fstr", b_fstring), ("fop", bf_op), ("frange", bf_range), ("findex", bf_index)]
BEGIN_O = [("arith", b_arith), ("sum", b_loop_sum), ("idx", b_list_index), ("while", b_while), ("num", bo_num),
           ("frange", bf_range), ("findex", bf_index), ("cnt", b_loop_count)]
MID_C = [("lc", m_listcomp), ("dict", m_dict), ("step", m_slice_step), ("def", m_func_default), ("sm", m_strmethods),
         ("sort", m_sorted_key), ("set", m_sets), ("bc", m_break_continue), ("ez", m_enumerate_zip), ("unp", m_unpack),
         ("try", m_try), ("nest", m_nested), ("fmt", m_str_format), ("fm", mf_method), ("fc", mf_comp)]
MID_O = [("dict", m_dict), ("bc", m_break_continue), ("nest", m_nested), ("unp", m_unpack), ("dg", mo_dict_get), ("def", m_func_default)]
ADV_C = [("mut", a_mutable_default), ("clo", a_closure), ("clo2", a_closure_fix), ("gen", a_generator), ("dec", a_decorator),
         ("args", a_args), ("rec", a_recursion), ("cls", a_class), ("ca", a_class_attr), ("scope", a_scope), ("alias", a_alias),
         ("st", a_sort_tuple), ("exc", a_exceptions), ("fs", af_slice)]
ADV_O = [("rec", a_recursion), ("dc", a_dictcomp), ("mf", a_map_filter), ("dec", a_decorator), ("clo2", a_closure_fix),
         ("args", a_args), ("bits", ao_bits), ("fnum", af_num), ("ca", a_class_attr), ("gen", a_generator), ("str", a_str_tricks)]

# ---------------- bilik sualları ----------------
K_BEGIN = mcqs([
    ("Python-da tək sətirlik şərh hansı simvolla başlayır?", "#", ["//", "/*", "--", "<!--"]),
    ("Hansı dəyişən adı Python-da düzgündür?", "my_var2", ["2my_var", "my-var", "my var", "class"]),
    ("input() funksiyası istifadəçidən oxuduğu dəyəri hansı tipdə qaytarır?", "str", ["int", "float", "bool", "list"]),
    ("Python-da kod blokları nə ilə müəyyən olunur?", "girinti (boşluqlar)", ["fiqurlu mötərizələr {}", "begin/end sözləri", "nöqtəli vergül", "dairəvi mötərizələr"]),
    ("Hansı tip dəyişdirilə bilməyən (immutable) tipdir?", "tuple", ["list", "dict", "set", "bytearray"]),
    ("len([1, [2, 3], 4]) ifadəsinin qiyməti nədir?", "3", ["4", "2", "5", "xəta verir"]),
    ("Hansı ifadə True qaytarır?", "3 in [1, 2, 3]", ["'a' in 'BANAN'", "4 in range(4)", "[1] in [1, 2]", "'x' == 'X'"]),
    ("range(5) hansı ədədləri verir?", "0, 1, 2, 3, 4", ["1, 2, 3, 4, 5", "0, 1, 2, 3, 4, 5", "1, 2, 3, 4", "5"]),
    ("Python-da funksiya hansı açar sözlə təyin olunur?", "def", ["function", "func", "define", "fn"]),
    ("Siyahının sonuna element əlavə edən metod hansıdır?", "append", ["add", "push", "insert_end", "extend_one"]),
    ("bool(\"\") ifadəsinin qiyməti nədir?", "False", ["True", "None", "\"\"", "0"]),
    ("Hansı əməliyyat qüvvətə yüksəltmədir?", "**", ["^", "pow^", "//", "%%"]),
    ("Python-da «bərabər deyil» operatoru hansıdır?", "!=", ["<>", "=!", "/=", "=/="]),
    ("print(\"A\", \"B\", sep=\"-\") nə çap edir?", "A-B", ["A B", "AB", "A-B-", "-A-B"]),
    ("Hansı tip Python-da əsas (built-in) tip deyil?", "char", ["int", "str", "float", "bool"]),
    ("Hansı funksiya dəyişənin tipini qaytarır?", "type()", ["typeof()", "class()", "kind()", "gettype()"]),
    ("int(\"7.5\") ifadəsi nə ilə nəticələnir?", "ValueError xətası", ["7", "8", "7.5", "0"]),
    ("Hansı açar söz dövrü dərhal dayandırır?", "break", ["stop", "exit", "continue", "return_loop"]),
    ("round(2.5) ifadəsinin Python 3-də qiyməti nədir?", "2", ["3", "2.5", "2.0", "3.0"]),
    ("Hansı ifadə boş lüğət (dict) yaradır?", "{}", ["[]", "()", "set()", "dict[]"]),
])
K_MID = mcqs([
    ("Lüğətdə (dict) olmayan açarı d[\"x\"] ilə oxumaq nəyə gətirib çıxarır?", "KeyError", ["None qaytarır", "0 qaytarır", "IndexError", "boş sətir qaytarır"]),
    ("Hansı ifadə {1, 2, 3} çoxluğuna 4 əlavə edir?", "s.add(4)", ["s.append(4)", "s.push(4)", "s.insert(4)", "s += 4"]),
    ("[1, 2, 3] * 2 ifadəsinin nəticəsi nədir?", "[1, 2, 3, 1, 2, 3]", ["[2, 4, 6]", "[1, 2, 3, 2]", "xəta verir", "[[1, 2, 3], [1, 2, 3]]"]),
    ("Funksiya return olmadan bitirsə nə qaytarır?", "None", ["0", "False", "boş sətir", "xəta verir"]),
    ("Hansı ifadə siyahını yerində tərsinə çevirir?", "a.reverse()", ["reversed(a)", "a[::-1]", "a.sort(-1)", "a.invert()"]),
    ("dict üzərində for k in d: dövrü nəyi gəzir?", "açarları", ["dəyərləri", "(açar, dəyər) cütlərini", "indeksləri", "heç nəyi — xəta verir"]),
    ("Hansı ifadə tuple-ı dəyişdirməyə cəhd edəndə xəta verir?", "t[0] = 5", ["t + (5,)", "t * 2", "len(t)", "t.count(5)"]),
    ("\"abc\" < \"abd\" ifadəsinin qiyməti nədir?", "True", ["False", "xəta verir", "None", "0"]),
    ("Hansı modul təsadüfi ədədlər üçündür?", "random", ["math", "rand", "os", "sys"]),
    ("with open(\"f.txt\") as f: konstruksiyasının əsas üstünlüyü nədir?", "fayl blokdan çıxanda avtomatik bağlanır", ["fayl daha sürətli oxunur", "fayl şifrələnir", "fayl yalnız oxumaq üçün kopyalanır", "xəta heç vaxt yaranmır"]),
    ("*args parametri funksiyanın içində hansı tipdədir?", "tuple", ["list", "dict", "set", "str"]),
    ("**kwargs parametri funksiyanın içində hansı tipdədir?", "dict", ["tuple", "list", "set", "str"]),
    ("Hansı ifadə a siyahısının dayaz (shallow) surətini yaradır?", "a.copy()", ["b = a", "a.clone()", "copy(a, deep=True)", "a.same()"]),
    ("\" \".join([\"a\", 1]) ifadəsi nə ilə nəticələnir?", "TypeError xətası", ["\"a 1\"", "\"a1\"", "[\"a\", 1]", "\"a\""]),
    ("Hansı funksiya iki siyahını cüt-cüt birləşdirir?", "zip()", ["map()", "pair()", "merge()", "join()"]),
    ("try blokunda xəta olmadıqda hansı blok işləyir?", "else", ["except", "catch", "error", "default"]),
    ("lambda x: x * 2 nədir?", "adsız (anonim) funksiya", ["siyahı", "generator", "sinif", "lüğət"]),
    ("Hansı ifadə 0-dan 9-a qədər cüt ədədlərin kvadratlarını verir?", "[x*x for x in range(10) if x % 2 == 0]", ["[x*x if x % 2 for x in range(10)]", "[for x in range(10): x*x]", "[x*x for x in range(0, 10, 3)]", "{x*x: x for x in range(10)}"]),
])
K_ADV = mcqs([
    ("Generator funksiyanı adi funksiyadan fərqləndirən açar söz hansıdır?", "yield", ["return", "async", "gen", "lambda"]),
    ("@staticmethod ilə təyin olunan metod ilk parametr kimi nə alır?", "heç nə (self və cls almır)", ["self", "cls", "sinfin adını", "obyektin surətini"]),
    ("@classmethod ilə təyin olunan metodun ilk parametri nədir?", "cls", ["self", "heç nə", "super", "obj"]),
    ("is və == operatorlarının fərqi nədir?", "is eyni obyekt olmasını, == dəyərlərin bərabərliyini yoxlayır", ["fərq yoxdur", "is dəyəri, == tipi yoxlayır", "is yalnız ədədlər üçündür", "== obyektin ünvanını yoxlayır"]),
    ("__init__ metodu nə vaxt çağırılır?", "obyekt yaradılanda", ["obyekt silinəndə", "sinif import olunanda", "print çağırılanda", "metod ilk dəfə çağırılanda"]),
    ("print(obj) çağırılanda hansı metod istifadə olunur?", "__str__", ["__init__", "__call__", "__len__", "__print__"]),
    ("GIL (Global Interpreter Lock) CPython-da nəyi məhdudlaşdırır?", "eyni anda yalnız bir thread-in Python bayt-kodunu icra etməsini", ["faylların açılmasını", "yaddaş həcmini", "proseslərin sayını", "rekursiyanın dərinliyini"]),
    ("Hansı konstruksiya kontekst menecerini (context manager) istifadə edir?", "with", ["try", "yield", "async", "global"]),
    ("functools.lru_cache dekoratoru nə edir?", "funksiyanın nəticələrini arqumentlərə görə yadda saxlayır", ["funksiyanı paralel işlədir", "funksiyanı asinxron edir", "yaddaşı təmizləyir", "funksiyanı yalnız bir dəfə işlədir"]),
    ("Sinifdə __len__ metodu təyin olunubsa, hansı çağırış onu işə salır?", "len(obj)", ["obj.len", "obj.size()", "count(obj)", "obj.length()"]),
    ("copy.deepcopy ilə copy.copy arasındakı fərq nədir?", "deepcopy daxili obyektlərin də surətini çıxarır", ["fərq yoxdur", "copy daha dərin surət çıxarır", "deepcopy yalnız siyahılar üçündür", "copy obyekti silir"]),
    ("Hansı ifadə generator ifadəsidir?", "(x * x for x in range(5))", ["[x * x for x in range(5)]", "{x * x for x in range(5)}", "{x: x * x for x in range(5)}", "list(range(5))"]),
    ("super() funksiyası nə üçün istifadə olunur?", "valideyn sinfin metodlarını çağırmaq üçün", ["yeni sinif yaratmaq üçün", "obyekti silmək üçün", "statik metod təyin etmək üçün", "modulu import etmək üçün"]),
    ("Python-da çoxsaylı varislikdə metod axtarış sırası necə adlanır?", "MRO", ["GIL", "PEP", "LEGB", "ABC"]),
    ("Dəyişən adlarının axtarış sırası (LEGB) hansıdır?", "Local, Enclosing, Global, Built-in", ["Global, Local, Enclosing, Built-in", "Built-in, Global, Enclosing, Local", "Local, Global, Enclosing, Built-in", "Enclosing, Local, Global, Built-in"]),
    ("@property dekoratoru nə edir?", "metodu atribut kimi oxumağa imkan verir", ["metodu statik edir", "atributu gizli edir", "metodu asinxron edir", "sinfi abstrakt edir"]),
])

BEGIN_C += K_BEGIN
MID_C += K_MID
ADV_C += K_ADV

LEVELS = {"beginner": (BEGIN_C, BEGIN_O), "intermediate": (MID_C, MID_O), "advanced": (ADV_C, ADV_O)}


# ======================= 2-ci dəst: əlavə bilik sualları =======================
K2_BEGIN = mcqs([
    ("Python-da tam ədəd bölməsinin qalığını hansı operator verir?", "%", ["//", "/", "**", "mod"]),
    ("len(\"salam\") ifadəsinin qiyməti nədir?", "5", ["4", "6", "\"salam\"", "xəta verir"]),
    ("Hansı ifadə siyahı (list) yaradır?", "[1, 2, 3]", ["(1, 2, 3)", "{1, 2, 3}", "<1, 2, 3>", "list: 1, 2, 3"]),
    ("Python-da «və» məntiqi operatoru necə yazılır?", "and", ["&&", "&", "AND()", "with"]),
    ("Hansı funksiya ədədin mütləq qiymətini qaytarır?", "abs()", ["fabs_int()", "mod()", "absolute()", "positive()"]),
    ("str(5) + str(3) ifadəsinin nəticəsi nədir?", "\"53\"", ["8", "\"8\"", "53 (tam ədəd)", "xəta verir"]),
    ("Şərt doğru olduqca təkrarlanan dövr hansı açar sözlə yazılır?", "while", ["for", "repeat", "loop", "until"]),
    ("Hansı ifadə x dəyişəninin 10-dan böyük və 20-dən kiçik olmasını yoxlayır?", "10 < x < 20", ["10 < x > 20", "x > 10 or x < 20", "x in 10..20", "10 <> x <> 20"]),
    ("max([3, 9, 2]) ifadəsinin qiyməti nədir?", "9", ["3", "2", "[9]", "14"]),
    ("Sətri kiçik hərflərə çevirən metod hansıdır?", "lower()", ["small()", "downcase()", "toLower()", "lowercase()"]),
], tid="k2")
K2_MID = mcqs([
    ("Lüğətin bütün (açar, dəyər) cütlərini qaytaran metod hansıdır?", "items()", ["keys()", "values()", "pairs()", "entries()"]),
    ("Siyahıdan dəyəri 5 olan ilk elementi silən metod hansıdır?", "a.remove(5)", ["a.pop(5)", "a.delete(5)", "del a[5]", "a.discard(5)"]),
    ("sorted() funksiyası ilə list.sort() metodunun fərqi nədir?", "sorted yeni siyahı qaytarır, sort isə siyahını yerində dəyişir və None qaytarır", ["fərq yoxdur", "sort yeni siyahı qaytarır", "sorted yalnız ədədləri sıralayır", "sort yalnız sətirləri sıralayır"]),
    ("Hansı ifadə {\"a\": 1} lüğətində \"b\" açarı yoxdursa 0 qaytarır?", "d.get(\"b\", 0)", ["d[\"b\"] or 0", "d.find(\"b\")", "d.value(\"b\", 0)", "d.get(0, \"b\")"]),
    ("set([1, 2, 2, 3]) ifadəsinin elementlərinin sayı neçədir?", "3", ["4", "2", "1", "xəta verir"]),
    ("Funksiya içində qlobal dəyişəni dəyişmək üçün hansı açar söz istifadə olunur?", "global", ["nonlocal", "static", "extern", "public"]),
    ("Hansı ifadə \"a,b,c\" sətrini [\"a\", \"b\", \"c\"] siyahısına çevirir?", "\"a,b,c\".split(\",\")", ["\"a,b,c\".join(\",\")", "list(\"a,b,c\")", "\"a,b,c\".strip(\",\")", "\"a,b,c\".partition(\",\")"]),
    ("enumerate([\"x\", \"y\"]) dövrdə hansı cütləri verir?", "(0, \"x\"), (1, \"y\")", ["(\"x\", 0), (\"y\", 1)", "(1, \"x\"), (2, \"y\")", "\"x\", \"y\"", "(0, 1)"]),
    ("raise açar sözü nə edir?", "istisna (xəta) yaradır", ["xətanı tutur", "funksiyadan qayıdır", "dövrü dayandırır", "dəyişəni artırır"]),
    ("Modulun yalnız bir funksiyasını idxal edən yazılış hansıdır?", "from math import sqrt", ["import sqrt from math", "include math.sqrt", "using math.sqrt", "import math(sqrt)"]),
], tid="k2")
K2_ADV = mcqs([
    ("__name__ == \"__main__\" şərti nəyi yoxlayır?", "faylın modul kimi idxal olunmayıb birbaşa işə salındığını", ["funksiyanın adını", "sinfin əsas sinif olduğunu", "proqramın xətasız işlədiyini", "Python versiyasını"]),
    ("Dekorator nədir?", "funksiyanı arqument kimi alıb davranışını genişləndirən funksiya", ["sinfin xüsusi atributu", "modulun şərhi", "dəyişənin tipi", "istisna növü"]),
    ("yield from ifadəsi nə edir?", "başqa generatorun bütün dəyərlərini ardıcıl ötürür", ["generatoru dayandırır", "generatoru siyahıya çevirir", "funksiyadan dəyər qaytarıb bitir", "istisna yaradır"]),
    ("__slots__ atributu sinifdə nə üçün istifadə olunur?", "obyektlərin atributlarını məhdudlaşdırıb yaddaşa qənaət etmək üçün", ["metodları gizlətmək üçün", "varisliyi qadağan etmək üçün", "statik metodlar yaratmaq üçün", "sinfi abstrakt etmək üçün"]),
    ("Abstrakt sinif yaratmaq üçün hansı modul istifadə olunur?", "abc", ["abstract", "typing", "functools", "collections"]),
    ("collections.Counter(\"aab\") obyektində \"a\" açarının dəyəri nədir?", "2", ["1", "3", "\"aa\"", "0"]),
    ("async def ilə təyin olunmuş funksiya çağırılanda dərhal nə qaytarır?", "korutin (coroutine) obyekti", ["funksiyanın nəticəsini", "None", "thread obyektini", "generator siyahısını"]),
    ("dataclass dekoratoru nə edir?", "sahələrə görə __init__, __repr__ və __eq__ metodlarını avtomatik yaradır", ["sinfi verilənlər bazasına yazır", "sinfi dəyişməz edir (həmişə)", "metodları statik edir", "sinfi JSON-a çevirir"]),
], tid="k2")
LEVELS2 = {"beginner": (BEGIN_C + K2_BEGIN, BEGIN_O), "intermediate": (MID_C + K2_MID, MID_O), "advanced": (ADV_C + K2_ADV, ADV_O)}
