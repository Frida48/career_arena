"""SQL: hər sual kiçik cədvəl(lər) və sorğudan ibarətdir. Cavab sorğunu həm SQLite-da, həm də PostgreSQL-də
real icra edərək alınır; iki baza eyni nəticəni verməyən sorğular atılır. Çoxsətirli nəticələr «; » ilə birləşdirilir."""
from skcore import Bad, mcqs

L = "sql"
NAMES = ["Ali", "Leyla", "Murad", "Aysel", "Kamran", "Nigar", "Elvin", "Sevda", "Orxan", "Lalə", "Tural", "Günay"]
DEPTS = ["IT", "HR", "Satış", "Maliyyə"]
CITIES = ["Bakı", "Gəncə", "Şəki", "Quba"]


def emp_table(r, n=6, nulls=False, mgr=False):
    names = r.sample(NAMES, n)
    rows = []
    for i, nm in enumerate(names, 1):
        dept = r.choice(DEPTS[:3])
        sal = r.choice(range(800, 3001, 100))
        if nulls and r.random() < 0.25:
            sal = None
        m = None
        if mgr and i > 1:
            m = r.randint(1, i - 1)
        rows.append((i, nm, dept, sal, m))
    return rows


def _v(x):
    if x is None:
        return "NULL"
    if isinstance(x, str):
        return "'" + x.replace("'", "''") + "'"
    return str(x)


def table_sql(name, cols, rows):
    create = f"CREATE TABLE {name} ({', '.join(f'{c} {t}' for c, t in cols)});"
    ins = f"INSERT INTO {name} VALUES " + ", ".join("(" + ", ".join(_v(x) for x in row) + ")" for row in rows) + ";"
    return create + "\n" + ins


def table_view(name, cols, rows):
    names = [c for c, _ in cols]
    data = [["NULL" if x is None else str(x) for x in row] for row in rows]
    w = [max(len(names[k]), *(len(d[k]) for d in data)) for k in range(len(names))]
    line = lambda vals: "-- " + " | ".join(v.ljust(w[k]) for k, v in enumerate(vals))
    return "\n".join([f"-- {name} cədvəli:", line(names)] + [line(d) for d in data])


def emp(r, n=6, nulls=False, mgr=False):
    rows = emp_table(r, n, nulls, mgr)
    if mgr:
        cols = [("id", "INT"), ("name", "VARCHAR(20)"), ("dept", "VARCHAR(20)"), ("salary", "INT"), ("manager_id", "INT")]
    else:
        cols = [("id", "INT"), ("name", "VARCHAR(20)"), ("dept", "VARCHAR(20)"), ("salary", "INT")]
        rows = [row[:4] for row in rows]
    return table_sql("employees", cols, rows), table_view("employees", cols, rows), rows


def q(setup, view, query, muts=(), extra=(), why="", ask=None, join="; "):
    d = dict(kind="out", lang=L, code=view + "\n\n" + query, run=(setup, query), muts=[(setup, m) for m in muts], extra=list(extra), why=why, join=join)
    if ask:
        d["ask"] = ask
    return d


def f(setup, view, query, cands, ask=None, why=""):
    d = dict(kind="fill", lang=L, code=view + "\n\n" + query, run=(setup, query), cands=list(cands), why=why)
    if ask:
        d["ask"] = ask
    return d


ASK1 = "Sorğunun nəticəsi nədir? (bir neçə sütun olduqda dəyərlər « | » ilə ayrılır)"
ASKN = "Sorğunun nəticəsində hansı sətirlər alınır? (sətirlər «; » ilə ayrılıb)"


# ======================= BAŞLANĞIC =======================
def b_where_count(r):
    s, v, rows = emp(r)
    t = r.choice(range(1000, 2600, 100))
    op = r.choice([">", ">=", "<", "<="])
    query = f"SELECT COUNT(*) FROM employees WHERE salary {op} {t};"
    muts = [f"SELECT COUNT(*) FROM employees WHERE salary {o} {t};" for o in [">", ">=", "<", "<=", "="] if o != op]
    return q(s, v, query, muts, ask=ASK1)


def b_order_limit(r):
    s, v, rows = emp(r)
    if len(set(x[3] for x in rows)) < len(rows):
        raise Bad
    k = r.randint(0, 1)
    d = r.choice(["ASC", "DESC"])
    query = f"SELECT name FROM employees ORDER BY salary {d} LIMIT 1{' OFFSET 1' if k else ''};"
    od = "DESC" if d == "ASC" else "ASC"
    muts = [f"SELECT name FROM employees ORDER BY salary {od} LIMIT 1{' OFFSET 1' if k else ''};", f"SELECT name FROM employees ORDER BY salary {d} LIMIT 1{'' if k else ' OFFSET 1'};",
            f"SELECT name FROM employees ORDER BY name {d} LIMIT 1;", f"SELECT name FROM employees ORDER BY id {d} LIMIT 1;", f"SELECT name FROM employees ORDER BY id LIMIT 1 OFFSET 2;"]
    return q(s, v, query, muts, ask=ASK1, why="OFFSET 1 ilk sətri buraxır.")


def b_distinct(r):
    s, v, rows = emp(r)
    query = r.choice(["SELECT COUNT(DISTINCT dept) FROM employees;", "SELECT COUNT(dept) FROM employees;"])
    muts = ["SELECT COUNT(DISTINCT dept) FROM employees;", "SELECT COUNT(dept) FROM employees;", "SELECT COUNT(DISTINCT salary) FROM employees;"]
    return q(s, v, query, [m for m in muts if m != query], ask=ASK1, why="COUNT(DISTINCT x) yalnız fərqli dəyərləri sayır.")


def b_between_in(r):
    s, v, rows = emp(r)
    a = r.choice(range(900, 2000, 100))
    b = a + r.choice([300, 500, 800])
    k = r.randint(0, 2)
    if k == 0:
        query = f"SELECT COUNT(*) FROM employees WHERE salary BETWEEN {a} AND {b};"
        muts = [f"SELECT COUNT(*) FROM employees WHERE salary > {a} AND salary < {b};", f"SELECT COUNT(*) FROM employees WHERE salary NOT BETWEEN {a} AND {b};"]
        why = "BETWEEN sərhədləri də daxil edir."
    elif k == 1:
        ds = r.sample(DEPTS[:3], 2)
        query = f"SELECT COUNT(*) FROM employees WHERE dept IN ('{ds[0]}', '{ds[1]}');"
        muts = [f"SELECT COUNT(*) FROM employees WHERE dept NOT IN ('{ds[0]}', '{ds[1]}');", f"SELECT COUNT(*) FROM employees WHERE dept = '{ds[0]}';"]
        why = ""
    else:
        ch = r.choice(["a", "e", "i"])
        query = f"SELECT COUNT(*) FROM employees WHERE name LIKE '%{ch}%';"
        muts = [f"SELECT COUNT(*) FROM employees WHERE name LIKE '{ch}%';", f"SELECT COUNT(*) FROM employees WHERE name LIKE '%{ch}';"]
        why = "% istənilən sayda (sıfır da daxil) simvolu əvəz edir."
    return q(s, v, query, muts, ask=ASK1, why=why)


def b_agg(r):
    s, v, rows = emp(r)
    fn = r.choice(["SUM", "MAX", "MIN"])
    d = r.choice(DEPTS[:3])
    if not any(x[2] == d for x in rows):
        raise Bad
    query = f"SELECT {fn}(salary) FROM employees WHERE dept = '{d}';"
    muts = [f"SELECT {g}(salary) FROM employees WHERE dept = '{d}';" for g in ["SUM", "MAX", "MIN"] if g != fn] + [f"SELECT {fn}(salary) FROM employees;"]
    return q(s, v, query, muts, ask=ASK1)


def b_select_where(r):
    s, v, rows = emp(r)
    d = r.choice(DEPTS[:3])
    t = r.choice(range(1000, 2600, 100))
    query = f"SELECT name FROM employees WHERE dept = '{d}' AND salary > {t} ORDER BY name;"
    muts = [f"SELECT name FROM employees WHERE dept = '{d}' OR salary > {t} ORDER BY name;", f"SELECT name FROM employees WHERE dept = '{d}' ORDER BY name;",
            f"SELECT name FROM employees WHERE salary > {t} ORDER BY name;", f"SELECT name FROM employees WHERE dept <> '{d}' AND salary > {t} ORDER BY name;"]
    return q(s, v, query, muts, ask=ASKN)


def b_arith(r):
    s, v, rows = emp(r)
    i = r.randint(1, 6)
    p = r.choice([10, 20, 50])
    query = f"SELECT salary + salary * {p} / 100 FROM employees WHERE id = {i};"
    return q(s, v, query, ask=ASK1)


def bf_kw(r):
    s, v, rows = emp(r)
    t = r.choice(range(1000, 2600, 100))
    query = f"SELECT COUNT(*) FROM employees ___ salary > {t};"
    return f(s, v, query, ["WHERE", "HAVING", "ORDER BY", "GROUP BY", "ON"], ask="Sorğunun nəticəsi «{out}» olması üçün ___ yerinə nə yazılmalıdır?")


def bf_agg(r):
    s, v, rows = emp(r)
    fn = r.choice(["SUM", "MAX", "MIN", "COUNT", "AVG"])
    query = "SELECT ___(salary) FROM employees;"
    vals = {"SUM": sum(x[3] for x in rows), "MAX": max(x[3] for x in rows), "MIN": min(x[3] for x in rows), "COUNT": len(rows)}
    if len(set(vals.values())) < 4:
        raise Bad
    return f(s, v, query, [fn] + [x for x in ["SUM", "MAX", "MIN", "COUNT", "AVG"] if x != fn], ask="Sorğunun nəticəsi «{out}» olması üçün ___ yerinə hansı funksiya yazılmalıdır?")


def bo_count(r):
    s, v, rows = emp(r, n=r.randint(6, 8))
    d = r.choice(DEPTS[:3])
    t = r.choice(range(1000, 2600, 100))
    return q(s, v, f"SELECT COUNT(*) FROM employees WHERE dept <> '{d}' OR salary < {t};", ask=ASK1)


def bo_sum(r):
    s, v, rows = emp(r)
    a, b = sorted(r.sample(range(1, 7), 2))
    return q(s, v, f"SELECT SUM(salary) FROM employees WHERE id BETWEEN {a} AND {b};", ask=ASK1)


# ======================= ORTA =======================
def m_group(r):
    s, v, rows = emp(r, n=8)
    k = r.randint(0, 2)
    if k == 0:
        query = "SELECT dept, COUNT(*) FROM employees GROUP BY dept ORDER BY dept;"
        muts = ["SELECT dept, COUNT(DISTINCT salary) FROM employees GROUP BY dept ORDER BY dept;", "SELECT dept, MAX(id) FROM employees GROUP BY dept ORDER BY dept;"]
    elif k == 1:
        query = "SELECT dept, SUM(salary) FROM employees GROUP BY dept ORDER BY 2 DESC LIMIT 1;"
        muts = ["SELECT dept, SUM(salary) FROM employees GROUP BY dept ORDER BY 2 LIMIT 1;", "SELECT dept, MAX(salary) FROM employees GROUP BY dept ORDER BY 2 DESC LIMIT 1;"]
    else:
        t = r.choice([1, 2])
        query = f"SELECT dept FROM employees GROUP BY dept HAVING COUNT(*) > {t} ORDER BY dept;"
        muts = [f"SELECT dept FROM employees GROUP BY dept HAVING COUNT(*) >= {t} ORDER BY dept;", f"SELECT dept FROM employees GROUP BY dept HAVING COUNT(*) < {t + 1} ORDER BY dept;"]
    return q(s, v, query, muts, ask=ASKN if k != 1 else ASK1, why="HAVING qruplaşdırmadan sonra qruplara şərt qoyur.")


def _two_tables(r):
    n = r.randint(5, 6)
    custs = [(i, nm, r.choice(CITIES[:3])) for i, nm in enumerate(r.sample(NAMES, n), 1)]
    orders = []
    oid = 100
    for _ in range(r.randint(5, 8)):
        oid += 1
        orders.append((oid, r.randint(1, n + 1), r.choice(range(10, 210, 10))))
    c1 = [("id", "INT"), ("name", "VARCHAR(20)"), ("city", "VARCHAR(20)")]
    c2 = [("id", "INT"), ("customer_id", "INT"), ("amount", "INT")]
    setup = table_sql("customers", c1, custs) + "\n" + table_sql("orders", c2, orders)
    view = table_view("customers", c1, custs) + "\n--\n" + table_view("orders", c2, orders)
    return setup, view, custs, orders


def m_join(r):
    s, v, custs, orders = _two_tables(r)
    k = r.randint(0, 3)
    if k == 0:
        query = "SELECT COUNT(*) FROM customers c JOIN orders o ON o.customer_id = c.id;"
        muts = ["SELECT COUNT(*) FROM customers c LEFT JOIN orders o ON o.customer_id = c.id;", "SELECT COUNT(*) FROM customers c RIGHT JOIN orders o ON o.customer_id = c.id;",
                "SELECT COUNT(*) FROM customers c CROSS JOIN orders o;"]
        a = ASK1
    elif k == 1:
        query = "SELECT COUNT(*) FROM customers c LEFT JOIN orders o ON o.customer_id = c.id;"
        muts = ["SELECT COUNT(*) FROM customers c JOIN orders o ON o.customer_id = c.id;", "SELECT COUNT(o.id) FROM customers c LEFT JOIN orders o ON o.customer_id = c.id;"]
        a = ASK1
    elif k == 2:
        query = "SELECT c.name FROM customers c LEFT JOIN orders o ON o.customer_id = c.id WHERE o.id IS NULL ORDER BY c.name;"
        muts = ["SELECT c.name FROM customers c JOIN orders o ON o.customer_id = c.id ORDER BY c.name LIMIT 2;", "SELECT c.name FROM customers c ORDER BY c.name LIMIT 1;"]
        a = ASKN
    else:
        query = "SELECT c.name, SUM(o.amount) FROM customers c JOIN orders o ON o.customer_id = c.id GROUP BY c.name ORDER BY 2 DESC, 1 LIMIT 1;"
        muts = ["SELECT c.name, MAX(o.amount) FROM customers c JOIN orders o ON o.customer_id = c.id GROUP BY c.name ORDER BY 2 DESC, 1 LIMIT 1;",
                "SELECT c.name, COUNT(*) FROM customers c JOIN orders o ON o.customer_id = c.id GROUP BY c.name ORDER BY 2 DESC, 1 LIMIT 1;"]
        a = ASK1
    return q(s, v, query, muts, ask=a, why="INNER JOIN yalnız uyğunluğu olan sətirləri, LEFT JOIN isə sol cədvəlin bütün sətirlərini qaytarır.")


def m_nulls(r):
    s, v, rows = emp(r, nulls=True)
    if not any(x[3] is None for x in rows) or all(x[3] is None for x in rows):
        raise Bad
    k = r.randint(0, 2)
    query = ["SELECT COUNT(*), COUNT(salary) FROM employees;", "SELECT COUNT(*) FROM employees WHERE salary IS NULL;",
             "SELECT SUM(COALESCE(salary, 0)) - SUM(salary) FROM employees;"][k]
    muts = ["SELECT COUNT(salary), COUNT(*) FROM employees;", "SELECT COUNT(*) FROM employees WHERE salary IS NOT NULL;"]
    return q(s, v, query, muts, ask=ASK1, why="COUNT(sütun) və aqreqat funksiyalar NULL-ları nəzərə almır.")


def m_case(r):
    s, v, rows = emp(r)
    t = r.choice(range(1200, 2400, 100))
    query = f"SELECT SUM(CASE WHEN salary >= {t} THEN 1 ELSE 0 END), SUM(CASE WHEN salary < {t} THEN salary ELSE 0 END) FROM employees;"
    muts = [f"SELECT SUM(CASE WHEN salary > {t} THEN 1 ELSE 0 END), SUM(CASE WHEN salary <= {t} THEN salary ELSE 0 END) FROM employees;"]
    return q(s, v, query, muts, ask=ASK1)


def m_subquery(r):
    s, v, rows = emp(r)
    k = r.randint(0, 1)
    if k == 0:
        query = "SELECT COUNT(*) FROM employees WHERE salary > (SELECT AVG(salary) FROM employees);"
        muts = ["SELECT COUNT(*) FROM employees WHERE salary >= (SELECT AVG(salary) FROM employees);", "SELECT COUNT(*) FROM employees WHERE salary < (SELECT AVG(salary) FROM employees);"]
    else:
        query = "SELECT name FROM employees WHERE salary = (SELECT MAX(salary) FROM employees) ORDER BY name;"
        muts = ["SELECT name FROM employees WHERE salary = (SELECT MIN(salary) FROM employees) ORDER BY name;", "SELECT name FROM employees ORDER BY name LIMIT 1;"]
    return q(s, v, query, muts, ask=ASK1 if k == 0 else ASKN)


def m_string(r):
    s, v, rows = emp(r)
    i = r.randint(1, 6)
    k = r.randint(0, 2)
    query = [f"SELECT UPPER(SUBSTR(name, 1, 3)) FROM employees WHERE id = {i};", f"SELECT LENGTH(name) + LENGTH(dept) FROM employees WHERE id = {i};",
             f"SELECT name || '-' || dept FROM employees WHERE id = {i};"][k]
    return q(s, v, query, ask=ASK1)


def m_update(r):
    s, v, rows = emp(r)
    d = r.choice(DEPTS[:3])
    p = r.choice([100, 200, 500])
    setup = s + f"\nUPDATE employees SET salary = salary + {p} WHERE dept = '{d}';\nDELETE FROM employees WHERE salary < 1000;"
    query = "SELECT COUNT(*), SUM(salary) FROM employees;"
    code_q = f"UPDATE employees SET salary = salary + {p} WHERE dept = '{d}';\nDELETE FROM employees WHERE salary < 1000;\n{query}"
    sp = dict(kind="out", lang=L, code=v + "\n\n" + code_q, run=(setup, query), muts=[(s + f"\nDELETE FROM employees WHERE salary < 1000;", query), (s, query)],
              extra=[], ask="Əmrlər ardıcıl icra olunduqdan sonra son sorğunun nəticəsi nədir?", join="; ")
    return sp


def mf_kw(r):
    s, v, rows = emp(r, n=8)
    query = "SELECT dept, COUNT(*) FROM employees ___ dept ORDER BY dept;"
    return f(s, v, query, ["GROUP BY", "ORDER BY", "WHERE", "HAVING", "PARTITION BY"], ask="Sorğunun nəticəsi «{out}» olması üçün ___ yerinə nə yazılmalıdır?")


def mo_join_sum(r):
    s, v, custs, orders = _two_tables(r)
    city = r.choice(CITIES[:3])
    return q(s, v, f"SELECT COALESCE(SUM(o.amount), 0) FROM customers c JOIN orders o ON o.customer_id = c.id WHERE c.city = '{city}';", ask=ASK1)


def mo_group_cnt(r):
    s, v, rows = emp(r, n=8)
    t = r.choice(range(1000, 2600, 100))
    return q(s, v, f"SELECT COUNT(*) FROM (SELECT dept FROM employees WHERE salary > {t} GROUP BY dept) t;", ask=ASK1)


# ======================= İRƏLİ =======================
def a_window(r):
    s, v, rows = emp(r, n=7)
    if len(set(x[3] for x in rows)) < 5:
        raise Bad
    k = r.randint(0, 2)
    if k == 0:
        query = "SELECT name FROM (SELECT name, ROW_NUMBER() OVER (PARTITION BY dept ORDER BY salary DESC, id) AS rn FROM employees) t WHERE rn = 1 ORDER BY name;"
        muts = ["SELECT name FROM (SELECT name, ROW_NUMBER() OVER (PARTITION BY dept ORDER BY salary, id) AS rn FROM employees) t WHERE rn = 1 ORDER BY name;",
                "SELECT name FROM (SELECT name, ROW_NUMBER() OVER (ORDER BY salary DESC, id) AS rn FROM employees) t WHERE rn <= 3 ORDER BY name;"]
        a = ASKN
    elif k == 1:
        i = r.randint(2, 7)
        query = f"SELECT running FROM (SELECT id, SUM(salary) OVER (ORDER BY id) AS running FROM employees) t WHERE id = {i};"
        muts = [f"SELECT running FROM (SELECT id, SUM(salary) OVER (ORDER BY id) AS running FROM employees) t WHERE id = {i - 1};",
                f"SELECT running FROM (SELECT id, SUM(salary) OVER () AS running FROM employees) t WHERE id = {i};"]
        a = ASK1
    else:
        i = r.randint(1, 7)
        query = f"SELECT rk FROM (SELECT id, DENSE_RANK() OVER (ORDER BY dept) AS rk FROM employees) t WHERE id = {i};"
        muts = [f"SELECT rk FROM (SELECT id, RANK() OVER (ORDER BY dept) AS rk FROM employees) t WHERE id = {i};",
                f"SELECT rk FROM (SELECT id, ROW_NUMBER() OVER (ORDER BY dept, id) AS rk FROM employees) t WHERE id = {i};"]
        a = ASK1
    return q(s, v, query, muts, ask=a, why="Pəncərə funksiyaları sətirləri qruplaşdırmadan, hər sətir üçün hesablama aparır.")


def a_not_in_null(r):
    s, v, rows = emp(r, mgr=True)
    k = r.randint(0, 1)
    if k == 0:
        query = "SELECT COUNT(*) FROM employees WHERE id NOT IN (SELECT manager_id FROM employees);"
        muts = ["SELECT COUNT(*) FROM employees e WHERE NOT EXISTS (SELECT 1 FROM employees x WHERE x.manager_id = e.id);",
                "SELECT COUNT(*) FROM employees WHERE id NOT IN (SELECT manager_id FROM employees WHERE manager_id IS NOT NULL);"]
        why = "Alt sorğuda NULL varsa, NOT IN heç bir sətir üçün TRUE olmur (müqayisə UNKNOWN qaytarır)."
    else:
        query = "SELECT COUNT(*) FROM employees e WHERE NOT EXISTS (SELECT 1 FROM employees x WHERE x.manager_id = e.id);"
        muts = ["SELECT COUNT(*) FROM employees WHERE id NOT IN (SELECT manager_id FROM employees);", "SELECT COUNT(DISTINCT manager_id) FROM employees;"]
        why = "NOT EXISTS NULL-lardan təsirlənmir."
    return q(s, v, query, muts, ask=ASK1, why=why)


def a_self_join(r):
    s, v, rows = emp(r, mgr=True)
    k = r.randint(0, 1)
    if k == 0:
        query = "SELECT COUNT(*) FROM employees e JOIN employees m ON e.manager_id = m.id WHERE e.salary > m.salary;"
        muts = ["SELECT COUNT(*) FROM employees e JOIN employees m ON e.manager_id = m.id WHERE e.salary < m.salary;",
                "SELECT COUNT(*) FROM employees e JOIN employees m ON e.manager_id = m.id;"]
    else:
        i = r.randint(2, 6)
        query = f"SELECT m.name FROM employees e JOIN employees m ON e.manager_id = m.id WHERE e.id = {i};"
        muts = [f"SELECT e.name FROM employees e JOIN employees m ON e.manager_id = m.id WHERE e.id = {i};", f"SELECT m.name FROM employees e JOIN employees m ON e.id = m.manager_id WHERE e.id = {i - 1};"]
    return q(s, v, query, muts, ask=ASK1)


def a_set_ops(r):
    a = sorted(r.sample(range(1, 10), 5))
    b = sorted(r.sample(range(1, 10), 5))
    setup = f"CREATE TABLE a (x INT);\nINSERT INTO a VALUES {', '.join(f'({x})' for x in a + a[:1])};\nCREATE TABLE b (x INT);\nINSERT INTO b VALUES {', '.join(f'({x})' for x in b)};"
    view = f"-- a cədvəli (x): {', '.join(map(str, a + a[:1]))}\n-- b cədvəli (x): {', '.join(map(str, b))}"
    op = r.choice(["UNION", "UNION ALL", "INTERSECT", "EXCEPT"])
    query = f"SELECT COUNT(*) FROM (SELECT x FROM a {op} SELECT x FROM b) t;"
    muts = [f"SELECT COUNT(*) FROM (SELECT x FROM a {o} SELECT x FROM b) t;" for o in ["UNION", "UNION ALL", "INTERSECT", "EXCEPT"] if o != op]
    return q(setup, view, query, muts, ask=ASK1, why="UNION, INTERSECT və EXCEPT təkrarları silir; UNION ALL isə saxlayır.")


def a_cte(r):
    n = r.randint(4, 8)
    setup = "CREATE TABLE dummy (x INT);"
    query = f"WITH RECURSIVE s(n, f) AS (\n    SELECT 1, 1\n    UNION ALL\n    SELECT n + 1, f * (n + 1) FROM s WHERE n < {n}\n)\nSELECT MAX(f) FROM s;"
    return q(setup, "-- (cədvəl tələb olunmur)", query, ask=ASK1, why="Rekursiv CTE hər addımda əvvəlki sətirdən yenisini yaradır.")


def a_correlated(r):
    s, v, rows = emp(r, n=8)
    query = "SELECT COUNT(*) FROM employees e WHERE salary > (SELECT AVG(salary) FROM employees x WHERE x.dept = e.dept);"
    muts = ["SELECT COUNT(*) FROM employees e WHERE salary > (SELECT AVG(salary) FROM employees);",
            "SELECT COUNT(*) FROM employees e WHERE salary >= (SELECT AVG(salary) FROM employees x WHERE x.dept = e.dept);"]
    return q(s, v, query, muts, ask=ASK1, why="Əlaqəli alt sorğu xarici sorğunun hər sətri üçün ayrıca hesablanır.")


def a_having_where(r):
    s, v, rows = emp(r, n=8)
    t = r.choice(range(1000, 2400, 100))
    query = f"SELECT COUNT(*) FROM (SELECT dept FROM employees WHERE salary > {t} GROUP BY dept HAVING COUNT(*) >= 2) t;"
    muts = [f"SELECT COUNT(*) FROM (SELECT dept FROM employees GROUP BY dept HAVING COUNT(*) >= 2) t;",
            f"SELECT COUNT(*) FROM (SELECT dept FROM employees WHERE salary > {t} GROUP BY dept) t;"]
    return q(s, v, query, muts, ask=ASK1, why="WHERE qruplaşdırmadan əvvəl sətirləri, HAVING isə sonra qrupları süzür.")


def a_lag(r):
    s, v, rows = emp(r, n=6)
    i = r.randint(2, 6)
    query = f"SELECT diff FROM (SELECT id, salary - LAG(salary) OVER (ORDER BY id) AS diff FROM employees) t WHERE id = {i};"
    muts = [f"SELECT diff FROM (SELECT id, salary - LEAD(salary) OVER (ORDER BY id) AS diff FROM employees) t WHERE id = {i};"]
    return q(s, v, query, muts, ask=ASK1)


def af_join(r):
    s, v, custs, orders = _two_tables(r)
    query = "SELECT COUNT(*) FROM customers c ___ orders o ON o.customer_id = c.id;"
    return f(s, v, query, ["LEFT JOIN", "JOIN", "RIGHT JOIN", "FULL JOIN", "CROSS JOIN"], ask="Sorğunun nəticəsi «{out}» olması üçün ___ yerinə nə yazılmalıdır?")


BEGIN_C = [("wc", b_where_count), ("ol", b_order_limit), ("dist", b_distinct), ("bi", b_between_in), ("agg", b_agg), ("sw", b_select_where),
           ("fkw", bf_kw), ("fagg", bf_agg)]
BEGIN_O = [("wc", b_where_count), ("cnt", bo_count), ("sum", bo_sum), ("ar", b_arith), ("agg", b_agg), ("bi", b_between_in)]
MID_C = [("grp", m_group), ("join", m_join), ("null", m_nulls), ("case", m_case), ("sub", m_subquery), ("str", m_string), ("upd", m_update), ("fkw", mf_kw)]
MID_O = [("js", mo_join_sum), ("gc", mo_group_cnt), ("case", m_case), ("upd", m_update), ("null", m_nulls), ("str", m_string)]
ADV_C = [("win", a_window), ("notin", a_not_in_null), ("self", a_self_join), ("set", a_set_ops), ("corr", a_correlated), ("hw", a_having_where), ("fj", af_join)]
ADV_O = [("win", a_window), ("self", a_self_join), ("set", a_set_ops), ("cte", a_cte), ("corr", a_correlated), ("lag", a_lag), ("hw", a_having_where), ("notin", a_not_in_null)]

K_BEGIN = mcqs([
    ("SQL nə deməkdir?", "Structured Query Language", ["Simple Query Language", "System Quality Logic", "Structured Question List", "Standard Query Logic"]),
    ("Cədvəldən məlumat oxumaq üçün hansı əmr istifadə olunur?", "SELECT", ["GET", "READ", "FETCH ALL", "SHOW ROWS"]),
    ("Cədvələ yeni sətir əlavə edən əmr hansıdır?", "INSERT INTO", ["ADD ROW", "UPDATE", "CREATE ROW", "PUT INTO"]),
    ("Mövcud sətirləri dəyişdirən əmr hansıdır?", "UPDATE", ["MODIFY", "ALTER", "CHANGE", "INSERT"]),
    ("Sətirləri silən əmr hansıdır?", "DELETE", ["REMOVE", "DROP ROW", "ERASE", "CLEAR"]),
    ("Nəticəni sıralamaq üçün hansı ifadə istifadə olunur?", "ORDER BY", ["SORT BY", "GROUP BY", "ARRANGE", "RANK BY"]),
    ("Yalnız fərqli dəyərləri qaytarmaq üçün hansı açar söz istifadə olunur?", "DISTINCT", ["UNIQUE ROWS", "DIFFERENT", "SINGLE", "ONLY"]),
    ("Dəyərin NULL olub-olmadığını necə yoxlamaq olar?", "salary IS NULL", ["salary = NULL", "salary == NULL", "salary EQUALS NULL", "ISNULL = salary"]),
    ("Sətrin hər hansı mətnlə başlamasını yoxlamaq üçün hansı ifadə uyğundur?", "name LIKE 'A%'", ["name LIKE '%A'", "name = 'A*'", "name STARTS 'A'", "name IN 'A%'"]),
    ("Cədvəli tamamilə (strukturu ilə birlikdə) silən əmr hansıdır?", "DROP TABLE", ["DELETE TABLE", "REMOVE TABLE", "TRUNCATE ROWS", "CLEAR TABLE"]),
    ("Birincili açar (PRIMARY KEY) haqqında hansı doğrudur?", "dəyərləri unikaldır və NULL ola bilməz", ["təkrarlana bilər", "NULL ola bilər", "hər cədvəldə bir neçə dənə olmalıdır", "yalnız mətn tipində olur"]),
    ("Sətirlərin sayını hansı funksiya qaytarır?", "COUNT()", ["SUM()", "NUMBER()", "TOTAL()", "LENGTH()"]),
])
K_MID = mcqs([
    ("WHERE ilə HAVING arasındakı fərq nədir?", "WHERE qruplaşdırmadan əvvəl sətirləri, HAVING isə sonra qrupları süzür", ["fərq yoxdur", "HAVING yalnız JOIN ilə işləyir", "WHERE aqreqat funksiyalarla işləyir, HAVING işləmir", "HAVING sətirləri sıralayır"]),
    ("Xarici açar (FOREIGN KEY) nə üçündür?", "cədvəllər arasında əlaqəni və istinad bütövlüyünü təmin etmək üçün", ["sorğunu sürətləndirmək üçün", "dəyərləri şifrələmək üçün", "cədvəli silmək üçün", "sətirləri sıralamaq üçün"]),
    ("LEFT JOIN nəyi qaytarır?", "sol cədvəlin bütün sətirlərini və sağdan uyğun gələnləri (yoxdursa NULL)", ["yalnız hər iki cədvəldə uyğun gələn sətirləri", "sağ cədvəlin bütün sətirlərini", "iki cədvəlin bütün kombinasiyalarını", "yalnız uyğun gəlməyən sətirləri"]),
    ("Hansı əmr cədvəlin strukturunu (sütun əlavə etmək və s.) dəyişir?", "ALTER TABLE", ["UPDATE TABLE", "MODIFY TABLE", "CHANGE TABLE", "SET TABLE"]),
    ("İndeks (index) nə üçün yaradılır?", "axtarış və süzgəc sorğularını sürətləndirmək üçün", ["məlumatı şifrələmək üçün", "təkrarlanan sətirləri silmək üçün", "cədvəlin ölçüsünü kiçiltmək üçün", "tranzaksiyaları idarə etmək üçün"]),
    ("GROUP BY ilə istifadə olunan SELECT-də qruplaşdırılmamış sütun necə göstərilməlidir?", "aqreqat funksiyanın içində", ["ORDER BY-da", "DISTINCT ilə", "alias ilə", "heç bir şəkildə — qadağandır"]),
    ("UNION ilə UNION ALL arasındakı fərq nədir?", "UNION təkrarlanan sətirləri silir, UNION ALL saxlayır", ["fərq yoxdur", "UNION ALL təkrarları silir", "UNION yalnız iki sütunla işləyir", "UNION ALL sıralayır"]),
    ("TRUNCATE TABLE ilə DELETE FROM (şərtsiz) arasındakı əsas fərq nədir?", "TRUNCATE bütün sətirləri tez silir və WHERE qəbul etmir", ["TRUNCATE cədvəlin strukturunu da silir", "DELETE WHERE qəbul etmir", "fərq yoxdur", "TRUNCATE yalnız bir sətir silir"]),
    ("Normallaşdırmanın əsas məqsədi nədir?", "məlumatın təkrarlanmasını və anomaliyaları azaltmaq", ["sorğuları qısaltmaq", "cədvəllərin sayını azaltmaq", "indeksləri silmək", "NULL dəyərləri qadağan etmək"]),
    ("COUNT(*) ilə COUNT(sütun) arasındakı fərq nədir?", "COUNT(sütun) NULL dəyərləri saymır", ["fərq yoxdur", "COUNT(*) NULL-ları saymır", "COUNT(sütun) təkrarları saymır", "COUNT(*) yalnız birincili açarı sayır"]),
])
K_ADV = mcqs([
    ("ACID xassələrindən «A» (Atomicity) nə deməkdir?", "tranzaksiya ya tam icra olunur, ya da heç icra olunmur", ["məlumat həmişə şifrələnir", "tranzaksiyalar paralel işləyir", "dəyişikliklər həmişə yadda qalır", "sorğular avtomatik optimallaşdırılır"]),
    ("Tranzaksiyada edilən dəyişiklikləri ləğv edən əmr hansıdır?", "ROLLBACK", ["UNDO", "CANCEL", "REVERT", "ABORT ALL"]),
    ("Pəncərə funksiyası (window function) GROUP BY-dan nə ilə fərqlənir?", "sətirləri bir sətrə yığmır, hər sətir üçün nəticə qaytarır", ["yalnız bir sətir qaytarır", "JOIN-i əvəz edir", "yalnız rəqəmlərlə işləyir", "indeks yaradır"]),
    ("RANK() ilə DENSE_RANK() arasındakı fərq nədir?", "bərabər dəyərlərdən sonra RANK sıranı atlayır, DENSE_RANK atlamır", ["fərq yoxdur", "DENSE_RANK sıranı atlayır", "RANK təkrarlanan dəyərləri silir", "DENSE_RANK yalnız GROUP BY ilə işləyir"]),
    ("SQL injection hücumunun qarşısını almaq üçün ən etibarlı üsul hansıdır?", "parametrləşdirilmiş sorğulardan (prepared statements) istifadə", ["sorğunu böyük hərflə yazmaq", "istifadəçi girişini sətirlə birləşdirmək", "yalnız SELECT istifadə etmək", "cədvəl adlarını gizlətmək"]),
    ("«Dirty read» hansı izolyasiya səviyyəsində mümkündür?", "READ UNCOMMITTED", ["READ COMMITTED", "REPEATABLE READ", "SERIALIZABLE", "heç birində"]),
    ("EXPLAIN əmri nə üçün istifadə olunur?", "sorğunun icra planını göstərmək üçün", ["cədvəlin strukturunu dəyişmək üçün", "xətaları izah etmək üçün", "istifadəçi hüquqlarını göstərmək üçün", "tranzaksiyanı başlatmaq üçün"]),
    ("Materiallaşdırılmış görünüş (materialized view) adi görünüşdən nə ilə fərqlənir?", "nəticəni fiziki olaraq saxlayır və yenilənməsi tələb olunur", ["heç bir məlumat saxlamır", "yalnız bir cədvəldən ola bilər", "avtomatik indeks yaradır", "dəyişiklik əmrlərini qəbul edir"]),
    ("Kompozit indeks (a, b) hansı sorğuda ən effektiv istifadə olunur?", "WHERE a = ? AND b = ?", ["WHERE b = ?", "WHERE a LIKE '%x'", "WHERE b > ? OR a < ?", "ORDER BY b"]),
    ("Üçüncü normal forma (3NF) nəyi tələb edir?", "açar olmayan sütunlar yalnız açardan asılı olmalı, bir-birindən keçid asılılığı olmamalıdır", ["hər cədvəldə ən çox üç sütun", "bütün sütunlar NULL ola bilməz", "hər cədvəldə üç indeks", "hər sətir üç dəfə saxlanılmalıdır"]),
])
BEGIN_C += K_BEGIN
MID_C += K_MID
ADV_C += K_ADV
LEVELS = {"beginner": (BEGIN_C, BEGIN_O), "intermediate": (MID_C, MID_O), "advanced": (ADV_C, ADV_O)}


# ======================= 2-ci dəst: əlavə bilik sualları =======================
K2_BEGIN = mcqs([
    ("Bütün sütunları seçmək üçün SELECT-dən sonra hansı simvol yazılır?", "*", ["%", "ALL()", "#", "&"]),
    ("Yeni cədvəl yaradan əmr hansıdır?", "CREATE TABLE", ["NEW TABLE", "MAKE TABLE", "ADD TABLE", "INSERT TABLE"]),
    ("Sütuna ləqəb (alias) vermək üçün hansı açar söz istifadə olunur?", "AS", ["IS", "TO", "NAME", "ALIAS"]),
    ("ORDER BY-da azalan sıra hansı açar sözlə göstərilir?", "DESC", ["DOWN", "REVERSE", "ASC", "LOWER"]),
    ("Nəticədəki sətirlərin sayını məhdudlaşdırmaq üçün (PostgreSQL, MySQL, SQLite) hansı ifadə istifadə olunur?", "LIMIT", ["TOP ONLY", "MAX ROWS", "FIRST", "COUNT"]),
    ("Dəyərin siyahıdakı dəyərlərdən biri olmasını yoxlayan operator hansıdır?", "IN", ["BETWEEN", "LIKE", "EXISTS", "ANY OF"]),
    ("Ədədi sütunun orta qiymətini hansı funksiya hesablayır?", "AVG()", ["MEAN()", "AVERAGE()", "MID()", "MEDIAN()"]),
    ("Şərtlərin hər ikisinin doğru olmasını tələb edən operator hansıdır?", "AND", ["OR", "NOT", "XOR", "ALSO"]),
    ("NOT NULL məhdudiyyəti nə deməkdir?", "sütunda boş (NULL) dəyər ola bilməz", ["sütun unikal olmalıdır", "sütun açar olmalıdır", "sütun yalnız ədəd saxlayır", "sütunun defolt dəyəri var"]),
    ("Cədvəldə hər sətri unikal müəyyən edən sütun necə adlanır?", "birincili açar (PRIMARY KEY)", ["xarici açar", "indeks", "görünüş (view)", "trigger"]),
], tid="k2")
K2_MID = mcqs([
    ("INNER JOIN nəyi qaytarır?", "hər iki cədvəldə şərtə uyğun gələn sətirləri", ["sol cədvəlin bütün sətirlərini", "sağ cədvəlin bütün sətirlərini", "iki cədvəlin bütün kombinasiyalarını", "uyğun gəlməyən sətirləri"]),
    ("COALESCE(a, b, c) nə qaytarır?", "NULL olmayan ilk dəyəri", ["ən böyük dəyəri", "dəyərlərin cəmini", "son dəyəri", "NULL dəyərlərin sayını"]),
    ("Görünüş (VIEW) nədir?", "saxlanılan sorğu əsasında virtual cədvəl", ["cədvəlin fiziki surəti", "indeks növü", "istifadəçi hüququ", "tranzaksiya növü"]),
    ("UNIQUE məhdudiyyəti nəyi təmin edir?", "sütundakı dəyərlərin təkrarlanmamasını", ["sütunun boş olmamasını", "sütunun indeksə çevrilməsini", "sütunun avtomatik artmasını", "sütunun xarici açar olmasını"]),
    ("Alt sorğu (subquery) harada istifadə oluna bilər?", "WHERE, FROM və SELECT hissələrində", ["yalnız WHERE-də", "yalnız FROM-da", "yalnız ORDER BY-da", "heç yerdə"]),
    ("CASE ifadəsi nə üçündür?", "şərtə görə fərqli dəyər qaytarmaq üçün", ["cədvəl yaratmaq üçün", "sətirləri silmək üçün", "tranzaksiya başlatmaq üçün", "indeks yaratmaq üçün"]),
    ("CROSS JOIN nəyi qaytarır?", "iki cədvəlin sətirlərinin bütün kombinasiyalarını", ["yalnız uyğun gələn sətirləri", "sol cədvəli", "unikal sətirləri", "NULL sətirləri"]),
    ("DEFAULT məhdudiyyəti nə edir?", "dəyər verilmədikdə sütuna avtomatik dəyər yazır", ["sütunu silir", "sütunu unikal edir", "sütunu boş saxlamağı qadağan edir", "sütunu indeksləyir"]),
    ("ON DELETE CASCADE nə edir?", "valideyn sətir silinəndə ona istinad edən sətirləri də silir", ["silinməni qadağan edir", "istinad edən sətirlərdə NULL yazır", "cədvəli silir", "heç nə etmir"]),
    ("Sətir funksiyası UPPER('baki') nə qaytarır?", "'BAKI'", ["'Baki'", "'baki'", "4", "NULL"]),
], tid="k2")
K2_ADV = mcqs([
    ("Ümumi cədvəl ifadəsi (CTE) hansı açar sözlə başlayır?", "WITH", ["CTE", "DEFINE", "TEMP", "AS TABLE"]),
    ("Phantom read nədir?", "eyni sorğu tranzaksiya daxilində təkrarlananda yeni sətirlərin görünməsi", ["təsdiqlənməmiş dəyişikliyin oxunması", "eyni sətrin fərqli dəyərinin oxunması", "indeksin pozulması", "cədvəlin silinməsi"]),
    ("Optimistic locking adətən necə həyata keçirilir?", "versiya sütunu ilə: yeniləmədə versiyanın dəyişmədiyi yoxlanılır", ["bütün cədvəli kilidləməklə", "tranzaksiyaları qadağan etməklə", "indeksləri silməklə", "yalnız oxuma rejimi ilə"]),
    ("Covering index nədir?", "sorğunun ehtiyac duyduğu bütün sütunları ehtiva edən və cədvələ müraciət tələb etməyən indeks", ["bütün cədvəlləri əhatə edən indeks", "yalnız birincili açar indeksi", "unikal indeks", "silinmiş indeks"]),
    ("Deadlock-un verilənlər bazasında tipik həlli nədir?", "tranzaksiyalardan biri ləğv edilir (rollback) və təkrar edilə bilər", ["hər iki tranzaksiya sonsuz gözləyir", "server yenidən başladılır", "cədvəl silinir", "indeks yenidən qurulur"]),
    ("Partisiyalama (partitioning) nə üçün istifadə olunur?", "böyük cədvəli məntiqi hissələrə bölərək sorğu və idarəetməni asanlaşdırmaq üçün", ["cədvəli şifrələmək üçün", "cədvəlin surətini çıxarmaq üçün", "istifadəçiləri qruplaşdırmaq üçün", "NULL dəyərləri silmək üçün"]),
    ("Trigger nədir?", "cədvəldə müəyyən hadisə (INSERT, UPDATE, DELETE) baş verəndə avtomatik işləyən prosedur", ["sorğunu sürətləndirən indeks", "istifadəçi rolu", "cədvəl növü", "ehtiyat nüsxə"]),
    ("Denormalizasiya nə vaxt məqsədəuyğun ola bilər?", "oxuma sürətini artırmaq üçün təkrarlanmanı qəbul etdikdə", ["həmişə — normallaşdırma zərərlidir", "yazma əməliyyatlarını sürətləndirmək üçün mütləq", "məlumat bütövlüyünü artırmaq üçün", "heç vaxt"]),
], tid="k2")
LEVELS2 = {"beginner": (BEGIN_C + K2_BEGIN, BEGIN_O), "intermediate": (MID_C + K2_MID, MID_O), "advanced": (ADV_C + K2_ADV, ADV_O)}
