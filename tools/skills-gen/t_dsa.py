"""Verilənlər strukturu və alqoritmlər: alqoritmlər Python kodu kimi verilir, cavab kodu real icra etməklə alınır.
Səhv variantlar alqoritmin tipik səhv versiyalarının (sərhəd, sıra, istiqamət) real nəticələridir."""
from skcore import Bad, mcqs

L = "python"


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
def b_stack(r):
    ops, code = [], "stack = []\n"
    v = r.randint(1, 5)
    for i in range(r.randint(5, 7)):
        if ops.count("push") > ops.count("pop") and r.random() < 0.4:
            ops.append("pop")
            code += "stack.pop()\n"
        else:
            ops.append("push")
            code += f"stack.append({v + i})\n"
    code += "print(stack[-1], len(stack))"
    mut = code.replace("stack.pop()", "stack.pop(0)").replace("print(stack[-1]", "print(stack[-1]")
    return out(code, [mut], why="Yığın (stack) LIFO prinsipi ilə işləyir: son daxil olan ilk çıxır.")


def b_queue(r):
    vals = r.sample(range(1, 20), 5)
    k = r.randint(1, 3)
    code = "from collections import deque\nq = deque()\n" + "".join(f"q.append({x})\n" for x in vals) + "for _ in range(%d):\n    q.popleft()\nprint(q[0], len(q))" % k
    mut = code.replace("q.popleft()", "q.pop()")
    return out(code, [mut], why="Növbə (queue) FIFO prinsipi ilə işləyir: ilk daxil olan ilk çıxır.")


def b_linear(r):
    xs = r.sample(range(1, 50), 8)
    t = r.choice(xs + [99])
    code = f"a = {xs}\nt = {t}\nsteps = 0\nfound = -1\nfor i, x in enumerate(a):\n    steps += 1\n    if x == t:\n        found = i\n        break\nprint(found, steps)"
    return out(code, why="Xətti axtarış elementləri bir-bir yoxlayır; tapılmasa bütün massiv yoxlanır.")


def b_binsearch(r):
    xs = sorted(r.sample(range(1, 100), r.randint(7, 15)))
    t = r.choice(xs + [r.randint(1, 100)])
    code = (f"a = {xs}\nt = {t}\nlo, hi, steps = 0, len(a) - 1, 0\nwhile lo <= hi:\n    steps += 1\n    mid = (lo + hi) // 2\n    if a[mid] == t:\n        break\n"
            f"    elif a[mid] < t:\n        lo = mid + 1\n    else:\n        hi = mid - 1\nprint(steps)")
    return out(code, ask="Bu ikili axtarış neçə addımda (dövrün neçə iterasiyasında) bitir? Proqram nə çap edir?",
               why="Hər addımda axtarış sahəsi təxminən yarıya enir.")


def b_maxmin(r):
    xs = r.sample(range(-20, 50), 7)
    code = f"a = {xs}\nbest = a[0]\nidx = 0\nfor i in range(1, len(a)):\n    if a[i] > best:\n        best = a[i]\n        idx = i\nprint(best, idx)"
    mut = code.replace("a[i] > best", "a[i] < best")
    return out(code, [mut])


def b_reverse(r):
    xs = r.sample(range(1, 20), 6)
    code = f"a = {xs}\ni, j = 0, len(a) - 1\nwhile i < j:\n    a[i], a[j] = a[j], a[i]\n    i += 1\n    j -= 1\nprint(a[1], a[-2])"
    return out(code, why="İki göstərici üsulu: uclardan mərkəzə doğru dəyişdirmə massivi tərsinə çevirir.")


def b_count(r):
    xs = [r.randint(1, 5) for _ in range(10)]
    code = f"a = {xs}\ncnt = {{}}\nfor x in a:\n    cnt[x] = cnt.get(x, 0) + 1\nbest = max(cnt, key=lambda k: (cnt[k], -k))\nprint(best, cnt[best])"
    return out(code, why="Lüğət (hash cədvəl) ilə tezliklər bir keçiddə sayılır.")


def bf_bound(r):
    xs = r.sample(range(1, 30), 6)
    code = f"a = {xs}\ns = 0\nfor i in range(___):\n    s += a[i]\nprint(s)"
    n = r.randint(2, 6)
    target_cands = [str(n), str(n - 1), str(n + 1) if n < 6 else "0", "len(a) - 1", "1, " + str(n)]
    if len(set(target_cands)) < 5:
        raise Bad
    return fill(code, target_cands, ask="Proqramın çıxışı «{out}» olması üçün ___ yerinə nə yazılmalıdır?")


# ======================= ORTA =======================
def m_bubble(r):
    xs = r.sample(range(1, 50), 6)
    k = r.randint(1, 3)
    code = (f"a = {xs}\nn = len(a)\nfor p in range({k}):\n    for j in range(n - 1 - p):\n        if a[j] > a[j + 1]:\n            a[j], a[j + 1] = a[j + 1], a[j]\nprint(a)")
    muts = [code.replace(f"range({k})", f"range({k + 1})"), code.replace("a[j] > a[j + 1]", "a[j] < a[j + 1]"), code.replace(f"range({k})", f"range({k - 1})") if k > 1 else code.replace("n - 1 - p", "n - 2 - p")]
    return out(code, muts, ask=f"Qabarcıq (bubble) çeşidləməsinin {k} keçidindən sonra massiv necə olacaq? Proqram nə çap edir?",
               why="Hər keçiddən sonra hələ yerləşməmiş ən böyük element sona çıxır.")


def m_selection(r):
    xs = r.sample(range(1, 50), 6)
    k = r.randint(1, 3)
    code = (f"a = {xs}\nfor i in range({k}):\n    m = i\n    for j in range(i + 1, len(a)):\n        if a[j] < a[m]:\n            m = j\n    a[i], a[m] = a[m], a[i]\nprint(a)")
    muts = [code.replace(f"range({k})", f"range({k + 1})"), code.replace("a[j] < a[m]", "a[j] > a[m]")]
    return out(code, muts, ask=f"Seçmə (selection) çeşidləməsinin {k} addımından sonra massiv necə olacaq?", why="Hər addımda qalan hissənin ən kiçik elementi öz yerinə qoyulur.")


def m_insertion(r):
    xs = r.sample(range(1, 50), 6)
    k = r.randint(2, 4)
    code = (f"a = {xs}\nfor i in range(1, {k}):\n    key = a[i]\n    j = i - 1\n    while j >= 0 and a[j] > key:\n        a[j + 1] = a[j]\n        j -= 1\n    a[j + 1] = key\nprint(a)")
    return out(code, [code.replace(f"range(1, {k})", f"range(1, {k + 1})")], ask=f"Daxiletmə (insertion) çeşidləməsi i = {k - 1} addımına qədər işlədikdən sonra massiv necə olacaq?")


BST = ("class Node:\n    def __init__(self, v):\n        self.v, self.l, self.r = v, None, None\n\n"
       "def insert(root, v):\n    if root is None:\n        return Node(v)\n    if v < root.v:\n        root.l = insert(root.l, v)\n    else:\n        root.r = insert(root.r, v)\n    return root\n\n")


def m_bst(r):
    xs = r.sample(range(1, 60), 7)
    order = r.choice(["pre", "post", "height"])
    if order == "pre":
        fn = "def walk(n, out):\n    if n:\n        out.append(n.v)\n        walk(n.l, out)\n        walk(n.r, out)\n\n"
        tail = "res = []\nwalk(root, res)\nprint(res)"
        q = "Ağac preorder (kök–sol–sağ) gəzildikdə hansı ardıcıllıq alınır?"
    elif order == "post":
        fn = "def walk(n, out):\n    if n:\n        walk(n.l, out)\n        walk(n.r, out)\n        out.append(n.v)\n\n"
        tail = "res = []\nwalk(root, res)\nprint(res)"
        q = "Ağac postorder (sol–sağ–kök) gəzildikdə hansı ardıcıllıq alınır?"
    else:
        fn = "def height(n):\n    if n is None:\n        return 0\n    return 1 + max(height(n.l), height(n.r))\n\n"
        tail = "print(height(root))"
        q = "Alınan ikili axtarış ağacının hündürlüyü (kökdən ən uzaq yarpağa qədər düyün sayı) neçədir?"
    code = BST + fn + f"root = None\nfor v in {xs}:\n    root = insert(root, v)\n" + tail
    muts = [code.replace(f"for v in {xs}:", f"for v in {sorted(xs)}:"), code.replace("if v < root.v:", "if v > root.v:")]
    return out(code, muts, ask=q)


GRAPH_NODES = "ABCDEFG"


def _graph(r, n):
    nodes = list(GRAPH_NODES[:n])
    edges = set()
    for i in range(1, n):
        edges.add((nodes[r.randrange(i)], nodes[i]))
    for _ in range(r.randint(1, 3)):
        a, b = r.sample(nodes, 2)
        edges.add(tuple(sorted((a, b))))
    adj = {x: sorted({b for a, b in edges if a == x} | {a for a, b in edges if b == x}) for x in nodes}
    return adj


def m_bfs(r):
    adj = _graph(r, r.randint(5, 7))
    start = r.choice(list(adj))
    code = (f"from collections import deque\ng = {adj}\nseen = {{'{start}'}}\nq = deque(['{start}'])\norder = []\nwhile q:\n    u = q.popleft()\n    order.append(u)\n"
            f"    for v in g[u]:\n        if v not in seen:\n            seen.add(v)\n            q.append(v)\nprint(''.join(order))")
    muts = [code.replace("u = q.popleft()", "u = q.pop()"), code.replace("for v in g[u]:", "for v in reversed(g[u]):")]
    return out(code, muts, ask="Qrafda eninə axtarış (BFS) zamanı təpələr hansı ardıcıllıqla ziyarət olunur?")


def m_dfs(r):
    adj = _graph(r, r.randint(5, 7))
    start = r.choice(list(adj))
    code = (f"g = {adj}\nseen = set()\norder = []\n\ndef dfs(u):\n    seen.add(u)\n    order.append(u)\n    for v in g[u]:\n        if v not in seen:\n            dfs(v)\n\n"
            f"dfs('{start}')\nprint(''.join(order))")
    muts = [code.replace("for v in g[u]:", "for v in reversed(g[u]):")]
    bfs = (f"from collections import deque\ng = {adj}\nseen = {{'{start}'}}\nq = deque(['{start}'])\norder = []\nwhile q:\n    u = q.popleft()\n    order.append(u)\n"
           f"    for v in g[u]:\n        if v not in seen:\n            seen.add(v)\n            q.append(v)\nprint(''.join(order))")
    return out(code, muts + [bfs], ask="Qrafda dərinə axtarış (DFS) zamanı təpələr hansı ardıcıllıqla ziyarət olunur?")


def m_hash_probe(r):
    m = r.choice([7, 11])
    keys = r.sample(range(10, 99), 5)
    code = (f"m = {m}\ntable = [None] * m\nfor k in {keys}:\n    i = k % m\n    while table[i] is not None:\n        i = (i + 1) % m\n    table[i] = k\nprint(table.index({keys[-1]}))")
    mut = code.replace("i = (i + 1) % m", "i = (i + 2) % m")
    return out(code, [mut], ask="Xətti yoxlama (linear probing) ilə hash cədvəlinə yerləşdirmədən sonra son açar hansı indeksdə olacaq?")


def m_linked(r):
    xs = r.sample(range(1, 20), 5)
    code = ("class N:\n    def __init__(self, v, nxt=None):\n        self.v, self.next = v, nxt\n\nhead = None\n" + "".join(f"head = N({x}, head)\n" for x in xs) +
            "prev, cur = None, head\nwhile cur:\n    cur.next, prev, cur = prev, cur, cur.next\nhead = prev\nres = []\nwhile head:\n    res.append(head.v)\n    head = head.next\nprint(res)")
    return out(code, why="Hər yeni düyün başa əlavə olunur (siyahı tərs qurulur), sonra siyahı tərsinə çevrilir.")


def m_recursion_calls(r):
    n = r.randint(4, 8)
    code = f"calls = 0\n\ndef fib(n):\n    global calls\n    calls += 1\n    if n < 2:\n        return n\n    return fib(n - 1) + fib(n - 2)\n\nprint(fib({n}), calls)"
    return out(code, why="Sadə rekursiv Fibonaççi eyni alt məsələləri dəfələrlə hesablayır — çağırış sayı eksponensial artır.")


def mf_mid(r):
    xs = sorted(r.sample(range(1, 100), 9))
    t = r.choice(xs)
    code = (f"a = {xs}\nt = {t}\nlo, hi = 0, len(a) - 1\nwhile lo <= hi:\n    mid = (lo + hi) // 2\n    if a[mid] == t:\n        print(mid)\n        break\n    elif a[mid] < t:\n        lo = ___\n    else:\n        hi = mid - 1")
    return fill(code, ["mid + 1", "mid", "mid - 1", "hi", "lo + 1"], ask="İkili axtarışın düzgün işləyib «{out}» çap etməsi üçün ___ yerinə nə yazılmalıdır?")


# ======================= İRƏLİ =======================
def a_dijkstra(r):
    nodes = list("ABCDEF")[: r.randint(5, 6)]
    edges = []
    for i in range(1, len(nodes)):
        edges.append((nodes[r.randrange(i)], nodes[i], r.randint(1, 9)))
    for _ in range(r.randint(2, 4)):
        a, b = r.sample(nodes, 2)
        edges.append((a, b, r.randint(1, 9)))
    g = {x: [] for x in nodes}
    for a, b, w in edges:
        g[a].append((b, w))
        g[b].append((a, w))
    tgt = nodes[-1]
    code = (f"import heapq\ng = {g}\ndist = {{v: float('inf') for v in g}}\ndist['A'] = 0\npq = [(0, 'A')]\nwhile pq:\n    d, u = heapq.heappop(pq)\n    if d > dist[u]:\n        continue\n"
            f"    for v, w in g[u]:\n        if d + w < dist[v]:\n            dist[v] = d + w\n            heapq.heappush(pq, (dist[v], v))\nprint(dist['{tgt}'])")
    return out(code, ask=f"Deykstra alqoritmi ilə A-dan {tgt}-yə ən qısa məsafə neçədir? Proqram nə çap edir?")


def a_topo(r):
    nodes = list("ABCDEF")[: r.randint(5, 6)]
    edges = set()
    for _ in range(r.randint(5, 8)):
        i, j = sorted(r.sample(range(len(nodes)), 2))
        edges.add((nodes[i], nodes[j]))
    perm = nodes[:]
    r.shuffle(perm)
    mp = dict(zip(nodes, perm))
    edges = sorted((mp[a], mp[b]) for a, b in edges)
    code = (f"import heapq\nedges = {edges}\nnodes = {sorted(nodes)}\nindeg = {{v: 0 for v in nodes}}\nadj = {{v: [] for v in nodes}}\nfor a, b in edges:\n    adj[a].append(b)\n    indeg[b] += 1\n"
            f"pq = [v for v in nodes if indeg[v] == 0]\nheapq.heapify(pq)\norder = []\nwhile pq:\n    u = heapq.heappop(pq)\n    order.append(u)\n    for v in adj[u]:\n        indeg[v] -= 1\n        if indeg[v] == 0:\n            heapq.heappush(pq, v)\nprint(''.join(order))")
    return out(code, ask="Kan alqoritmi ilə topoloji sıralama (hər addımda əlifbaca ən kiçik təpə seçilir) hansı ardıcıllığı verir?")


def a_lcs(r):
    a = "".join(r.choice("ABCD") for _ in range(r.randint(5, 7)))
    b = "".join(r.choice("ABCD") for _ in range(r.randint(5, 7)))
    code = (f"a, b = '{a}', '{b}'\ndp = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]\nfor i in range(1, len(a) + 1):\n    for j in range(1, len(b) + 1):\n"
            f"        if a[i - 1] == b[j - 1]:\n            dp[i][j] = dp[i - 1][j - 1] + 1\n        else:\n            dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])\nprint(dp[len(a)][len(b)])")
    return out(code, ask=f"«{a}» və «{b}» sətirlərinin ən uzun ortaq alt ardıcıllığının (LCS) uzunluğu neçədir? Proqram nə çap edir?")


def a_knapsack(r):
    n = 4
    w = [r.randint(1, 6) for _ in range(n)]
    v = [r.randint(2, 15) for _ in range(n)]
    cap = r.randint(6, 12)
    code = (f"w = {w}\nv = {v}\ncap = {cap}\ndp = [0] * (cap + 1)\nfor i in range(len(w)):\n    for c in range(cap, w[i] - 1, -1):\n        dp[c] = max(dp[c], dp[c - w[i]] + v[i])\nprint(dp[cap])")
    mut = code.replace(f"for c in range(cap, w[i] - 1, -1):", "for c in range(w[i], cap + 1):")
    return out(code, [mut], ask="0/1 bel çantası məsələsində (hər əşya ən çox bir dəfə) maksimal dəyər neçədir?",
               why="Tutum azalan istiqamətdə gəzilir ki, hər əşya yalnız bir dəfə götürülsün; artan istiqamət əşyanın təkrar götürülməsinə imkan verir.")


def a_coins(r):
    coins = sorted(r.sample([1, 2, 3, 5, 7, 10], 3))
    amt = r.randint(8, 20)
    k = r.randint(0, 1)
    if k == 0:
        code = f"coins = {coins}\namt = {amt}\nways = [1] + [0] * amt\nfor c in coins:\n    for x in range(c, amt + 1):\n        ways[x] += ways[x - c]\nprint(ways[amt])"
        q = "Məbləği verilmiş sikkələrlə neçə üsulla toplamaq olar (sıra nəzərə alınmır)?"
    else:
        code = f"coins = {coins}\namt = {amt}\nINF = float('inf')\nbest = [0] + [INF] * amt\nfor x in range(1, amt + 1):\n    for c in coins:\n        if c <= x:\n            best[x] = min(best[x], best[x - c] + 1)\nprint(best[amt])"
        q = "Məbləği toplamaq üçün minimum neçə sikkə lazımdır?"
    return out(code, ask=q)


def a_heap(r):
    xs = r.sample(range(1, 50), 7)
    k = r.randint(2, 3)
    code = f"import heapq\nh = []\nfor x in {xs}:\n    heapq.heappush(h, x)\nfor _ in range({k}):\n    heapq.heappop(h)\nprint(h[0], len(h))"
    return out(code, why="heapq minimum-yığındır: heappop həmişə ən kiçik elementi çıxarır, h[0] isə ən kiçiyidir.")


def a_union_find(r):
    n = r.randint(6, 9)
    pairs = [tuple(r.sample(range(n), 2)) for _ in range(r.randint(3, 6))]
    code = (f"n = {n}\nparent = list(range(n))\n\ndef find(x):\n    while parent[x] != x:\n        parent[x] = parent[parent[x]]\n        x = parent[x]\n    return x\n\n"
            f"for a, b in {pairs}:\n    parent[find(a)] = find(b)\nprint(len({{find(x) for x in range(n)}}))")
    return out(code, ask="Birləşdirmələrdən sonra neçə ayrı komponent (çoxluq) qalır?")


def a_edit(r):
    a = "".join(r.choice("abcde") for _ in range(r.randint(4, 6)))
    b = "".join(r.choice("abcde") for _ in range(r.randint(4, 6)))
    code = (f"a, b = '{a}', '{b}'\nm, n = len(a), len(b)\ndp = [[0] * (n + 1) for _ in range(m + 1)]\nfor i in range(m + 1):\n    dp[i][0] = i\nfor j in range(n + 1):\n    dp[0][j] = j\n"
            f"for i in range(1, m + 1):\n    for j in range(1, n + 1):\n        cost = 0 if a[i - 1] == b[j - 1] else 1\n        dp[i][j] = min(dp[i - 1][j] + 1, dp[i][j - 1] + 1, dp[i - 1][j - 1] + cost)\nprint(dp[m][n])")
    return out(code, ask=f"«{a}» sətrini «{b}» sətrinə çevirmək üçün minimum redaktə məsafəsi (Levenştein) neçədir?")


def a_intervals(r):
    iv = sorted([(s, s + r.randint(1, 5)) for s in r.sample(range(0, 20), 5)])
    r.shuffle(iv)
    code = f"iv = {iv}\niv.sort()\nmerged = [list(iv[0])]\nfor s, e in iv[1:]:\n    if s <= merged[-1][1]:\n        merged[-1][1] = max(merged[-1][1], e)\n    else:\n        merged.append([s, e])\nprint(len(merged), sum(e - s for s, e in merged))"
    return out(code, ask="Kəsişən intervallar birləşdirildikdən sonra neçə interval qalır və onların ümumi uzunluğu nə qədərdir?")


def a_complexity(r):
    n = r.choice([8, 16, 32, 64])
    k = r.randint(0, 2)
    code = [f"n = {n}\nc = 0\ni = 1\nwhile i < n:\n    i *= 2\n    c += 1\nprint(c)",
            f"n = {n}\nc = 0\nfor i in range(n):\n    j = 1\n    while j < n:\n        j *= 2\n        c += 1\nprint(c)",
            f"n = {n // 4}\nc = 0\nfor i in range(n):\n    for j in range(i, n):\n        c += 1\nprint(c)"][k]
    return out(code, ask="Proqram neçə əməliyyat saydığını çap edir? (c-nin son qiyməti)", why="Ölçünün iki dəfə artması log n, iç-içə dövrlər isə n·log n və ya n² qədər addım verir.")


def af_dp(r):
    n = r.randint(5, 10)
    code = f"dp = [0] * ({n} + 1)\ndp[0] = dp[1] = 1\nfor i in range(2, {n} + 1):\n    dp[i] = dp[i - 1] + ___\nprint(dp[{n}])"
    return fill(code, ["dp[i - 2]", "dp[i - 1]", "dp[i]", "i - 2", "dp[i - 2] + 1"], ask="Pilləkən məsələsi (1 və ya 2 addım) üçün proqramın «{out}» çap etməsi üçün ___ yerinə nə yazılmalıdır?")


def tpl(f, **kw):
    return lambda r: f(r, **kw)


BEGIN_C = [("stack", b_stack), ("queue", b_queue), ("lin", b_linear), ("bin", b_binsearch), ("mm", b_maxmin), ("rev", b_reverse), ("cnt", b_count), ("fb", bf_bound)]
BEGIN_O = [("stack", b_stack), ("queue", b_queue), ("lin", b_linear), ("bin", b_binsearch), ("cnt", b_count)]
MID_C = [("bub", m_bubble), ("sel", m_selection), ("ins", m_insertion), ("bst", m_bst), ("bfs", m_bfs), ("dfs", m_dfs), ("hash", m_hash_probe),
         ("ll", m_linked), ("rc", m_recursion_calls), ("fmid", mf_mid)]
MID_O = [("bst", m_bst), ("bfs", m_bfs), ("dfs", m_dfs), ("hash", m_hash_probe), ("rc", m_recursion_calls), ("bin", b_binsearch)]
ADV_C = [("dij", a_dijkstra), ("topo", a_topo), ("lcs", a_lcs), ("ks", a_knapsack), ("coins", a_coins), ("heap", a_heap), ("uf", a_union_find),
         ("edit", a_edit), ("iv", a_intervals), ("cx", a_complexity), ("fdp", af_dp)]
ADV_O = [("dij", a_dijkstra), ("topo", a_topo), ("lcs", a_lcs), ("ks", a_knapsack), ("coins", a_coins), ("heap", a_heap), ("uf", a_union_find),
         ("edit", a_edit), ("cx", a_complexity)]

K_BEGIN = mcqs([
    ("Yığın (stack) hansı prinsiplə işləyir?", "LIFO — son daxil olan ilk çıxır", ["FIFO — ilk daxil olan ilk çıxır", "təsadüfi", "prioritetə görə", "əlifba sırası ilə"]),
    ("Növbə (queue) hansı prinsiplə işləyir?", "FIFO — ilk daxil olan ilk çıxır", ["LIFO — son daxil olan ilk çıxır", "təsadüfi", "ən kiçik element birinci", "ən böyük element birinci"]),
    ("Massivdə indekslə elementə müraciətin mürəkkəbliyi nədir?", "O(1)", ["O(n)", "O(log n)", "O(n²)", "O(n log n)"]),
    ("Çeşidlənmiş massivdə ikili axtarışın mürəkkəbliyi nədir?", "O(log n)", ["O(n)", "O(1)", "O(n log n)", "O(n²)"]),
    ("Çeşidlənməmiş massivdə xətti axtarışın ən pis hal mürəkkəbliyi nədir?", "O(n)", ["O(1)", "O(log n)", "O(n²)", "O(2ⁿ)"]),
    ("İkili axtarışın tətbiqi üçün massiv necə olmalıdır?", "çeşidlənmiş", ["boş olmayan, istənilən sırada", "yalnız müsbət ədədlərdən ibarət", "tək sayda elementli", "təkrarsız və çeşidlənməmiş"]),
    ("Əlaqəli siyahının (linked list) massivdən üstünlüyü nədir?", "əvvələ element əlavə etmək O(1)-dir", ["indekslə müraciət O(1)-dir", "daha az yaddaş tutur", "ikili axtarış mümkündür", "elementlər yaddaşda ardıcıl yerləşir"]),
    ("Hash cədvəldə orta halda axtarışın mürəkkəbliyi nədir?", "O(1)", ["O(n)", "O(log n)", "O(n log n)", "O(n²)"]),
    ("Rekursiyada mütləq olmalı olan şərt necə adlanır?", "baza (dayanma) halı", ["dövr şərti", "başlanğıc dəyişən", "qlobal sayğac", "istisna halı"]),
    ("Brauzerdə «Geri» düyməsinin işləməsi üçün hansı strukturdan istifadə etmək təbiidir?", "yığın (stack)", ["növbə (queue)", "hash cədvəl", "ikili axtarış ağacı", "qraf"]),
])
K_MID = mcqs([
    ("Qabarcıq çeşidləməsinin ən pis hal mürəkkəbliyi nədir?", "O(n²)", ["O(n log n)", "O(n)", "O(log n)", "O(1)"]),
    ("Birləşdirmə (merge sort) çeşidləməsinin mürəkkəbliyi nədir?", "O(n log n)", ["O(n²)", "O(n)", "O(log n)", "O(2ⁿ)"]),
    ("İkili axtarış ağacının (BST) inorder gəzintisi nəyi verir?", "elementləri artan sırada", ["elementləri əlavə olunma sırasında", "elementləri azalan sırada", "yalnız yarpaqları", "kökü və yarpaqları"]),
    ("BFS hansı struktur üzərində qurulur?", "növbə (queue)", ["yığın (stack)", "heap", "hash cədvəl", "massiv sıralaması"]),
    ("Çəkisiz qrafda iki təpə arasında ən qısa yolu (kənar sayına görə) hansı alqoritm tapır?", "BFS", ["DFS", "Bubble sort", "Binary search", "Kruskal"]),
    ("Sabit (stable) çeşidləmə nə deməkdir?", "bərabər açarlı elementlərin ilkin nisbi sırası saxlanılır", ["alqoritm həmişə O(n log n)-dir", "əlavə yaddaş istifadə olunmur", "massiv dəyişdirilmir", "təkrarlar silinir"]),
    ("Quicksort-un ən pis hal mürəkkəbliyi nədir?", "O(n²)", ["O(n log n)", "O(n)", "O(log n)", "O(n³)"]),
    ("Heap (yığın) strukturunda minimum elementi tapmaq (min-heap) neçə vaxt alır?", "O(1)", ["O(log n)", "O(n)", "O(n log n)", "O(n²)"]),
    ("Tarazlanmış ikili axtarış ağacında axtarışın mürəkkəbliyi nədir?", "O(log n)", ["O(n)", "O(1)", "O(n²)", "O(√n)"]),
    ("Qrafı qonşuluq siyahısı ilə saxlamağın yaddaş tələbi nədir?", "O(V + E)", ["O(V²)", "O(E²)", "O(V·E)", "O(1)"]),
])
K_ADV = mcqs([
    ("Deykstra alqoritmi hansı halda düzgün işləmir?", "mənfi çəkili kənarlar olduqda", ["qraf istiqamətli olduqda", "qrafda dövr olduqda", "çəkilər eyni olduqda", "təpələr çox olduqda"]),
    ("Mənfi çəkili kənarları olan qrafda ən qısa yol üçün hansı alqoritm uyğundur?", "Bellman–Ford", ["Deykstra", "Prim", "BFS", "Kruskal"]),
    ("Dinamik proqramlaşdırmanın əsas şərtləri hansılardır?", "üst-üstə düşən alt məsələlər və optimal alt struktur", ["yalnız rekursiya", "acgöz seçim xassəsi", "çeşidlənmiş giriş", "sabit yaddaş"]),
    ("Minimal örtücü ağacı (MST) hansı alqoritm tapır?", "Kruskal və ya Prim", ["Deykstra", "Floyd–Warshall", "BFS", "Topoloji sıralama"]),
    ("Topoloji sıralama hansı qraflar üçün mümkündür?", "istiqamətli dövrsüz qraflar (DAG)", ["istənilən qraf", "istiqamətsiz qraflar", "tam qraflar", "dövrlü qraflar"]),
    ("Memoizasiya nədir?", "hesablanmış nəticələri yadda saxlayıb təkrar hesablamamaq", ["rekursiyanı dövrə çevirmək", "massivi çeşidləmək", "yaddaşı azad etmək", "qrafı gəzmək"]),
    ("Amortizasiya olunmuş O(1) (məs. dinamik massivə append) nə deməkdir?", "bəzən baha əməliyyat olsa da, ardıcıl əməliyyatların orta dəyəri sabitdir", ["hər əməliyyat mütləq O(1)-dir", "əməliyyat heç vaxt baha olmur", "ən pis hal O(1)-dir", "yaddaş istifadə olunmur"]),
    ("Trie (prefiks ağacı) nə üçün səmərəlidir?", "sətirləri prefiksə görə axtarmaq və avtomatik tamamlamaq üçün", ["ədədləri çeşidləmək üçün", "qrafda ən qısa yol üçün", "matrisləri vurmaq üçün", "faylları sıxmaq üçün"]),
])
BEGIN_C += K_BEGIN
MID_C += K_MID
ADV_C += K_ADV
LEVELS = {"beginner": (BEGIN_C, BEGIN_O), "intermediate": (MID_C, MID_O), "advanced": (ADV_C, ADV_O)}
