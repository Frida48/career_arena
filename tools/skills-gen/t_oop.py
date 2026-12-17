"""OOP: inkapsulyasiya, varislik, polimorfizm, abstraksiya. Kod nümunələri Python və Java-da verilir və real icra olunur."""
from skcore import Bad, mcqs

NAMES = ["Ali", "Leyla", "Murad", "Aysel", "Kamran", "Nigar"]


def out(code, lang="python", muts=(), extra=(), why="", ask=None):
    d = dict(kind="out", lang=lang, code=code.strip("\n"), muts=[m.strip("\n") for m in muts], extra=list(extra), why=why)
    if ask:
        d["ask"] = ask
    return d


def fill(code, cands, lang="python", space=(), why="", ask=None):
    d = dict(kind="fill", lang=lang, code=code.strip("\n"), cands=list(cands), space=list(space), why=why)
    if ask:
        d["ask"] = ask
    return d


# ======================= BAŞLANĞIC =======================
def b_object(r):
    n = r.choice(NAMES)
    a, b = r.randint(18, 40), r.randint(1, 5)
    code = (f"class Student:\n    def __init__(self, name, age):\n        self.name = name\n        self.age = age\n\n    def birthday(self):\n        self.age += 1\n\n"
            f"s = Student(\"{n}\", {a})\n" + "s.birthday()\n" * b + "print(s.name, s.age)")
    return out(code, why="Hər metod çağırışı obyektin öz atributunu dəyişir.")


def b_two_objects(r):
    a, b = r.randint(1, 9), r.randint(1, 9)
    code = (f"class Box:\n    def __init__(self, v):\n        self.v = v\n\nx = Box({a})\ny = Box({a})\nz = x\nz.v += {b}\nprint(x.v, y.v, x is z, x is y)")
    return out(code, extra=[f"{a} {a} True False", f"{a + b} {a + b} True True", f"{a + b} {a} False False", f"{a} {a + b} True False"],
               why="z = x yeni obyekt yaratmır — eyni obyektə ikinci addır; y isə ayrıca obyektdir.")


def b_class_attr(r):
    a = r.randint(1, 5)
    code = (f"class Counter:\n    total = 0\n\n    def __init__(self):\n        Counter.total += {a}\n\nc1 = Counter()\nc2 = Counter()\nc3 = Counter()\nprint(Counter.total, c1.total)")
    return out(code, why="Sinif atributu bütün obyektlər üçün ümumidir.")


def b_inherit(r):
    a = r.randint(2, 9)
    code = (f"class Animal:\n    def __init__(self, legs):\n        self.legs = legs\n\n    def info(self):\n        return f\"{{self.sound()}}-{{self.legs}}\"\n\n    def sound(self):\n        return \"...\"\n\n"
            f"class Dog(Animal):\n    def sound(self):\n        return \"hav\"\n\nclass Fish(Animal):\n    pass\n\nprint(Dog({a}).info(), Fish(0).info())")
    return out(code, why="Alt sinif metodu yenidən təyin edir (override); təyin etməyən sinif valideynin metodunu istifadə edir.")


def b_str(r):
    a, b = r.randint(1, 9), r.randint(1, 9)
    code = (f"class Point:\n    def __init__(self, x, y):\n        self.x, self.y = x, y\n\n    def __str__(self):\n        return f\"({{self.x}};{{self.y}})\"\n\np = Point({a}, {b})\nprint(p, str(p) == \"({a};{b})\")")
    return out(code, why="print obyekti çap edəndə __str__ metodunu çağırır.")


def bf_self(r):
    a = r.randint(2, 9)
    code = f"class Car:\n    def __init__(self, speed):\n        ___.speed = speed\n\n    def faster(self):\n        self.speed += 10\n\nc = Car({a})\nc.faster()\nprint(c.speed)"
    return fill(code, ["self", "this", "Car", "cls", "super()"], ask="Proqramın «{out}» çap etməsi üçün ___ yerinə nə yazılmalıdır?")


def bo_counter(r):
    a, b = r.randint(1, 9), r.randint(2, 5)
    code = f"class Acc:\n    def __init__(self, start):\n        self.v = start\n\n    def add(self, k):\n        self.v += k\n        return self\n\na = Acc({a})\na.add({b}).add({b}).add(1)\nprint(a.v)"
    return out(code, why="return self metod zəncirini mümkün edir.")


# ======================= ORTA =======================
def m_super(r):
    a, b = r.randint(1, 9), r.randint(1, 9)
    code = (f"class A:\n    def __init__(self):\n        self.v = {a}\n\n    def get(self):\n        return self.v\n\nclass B(A):\n    def __init__(self):\n        super().__init__()\n        self.v += {b}\n\n"
            f"    def get(self):\n        return super().get() * 2\n\nprint(B().get(), A().get())")
    return out(code, extra=[f"{a * 2} {a}", f"{a + b} {a}", f"{(a + b) * 2} {a + b}", f"{a + b * 2} {a}"])


def m_poly(r):
    a, b = r.randint(2, 9), r.randint(2, 9)
    code = (f"class Shape:\n    def area(self):\n        return 0\n\nclass Sq(Shape):\n    def __init__(self, s):\n        self.s = s\n\n    def area(self):\n        return self.s * self.s\n\n"
            f"class Rect(Shape):\n    def __init__(self, w, h):\n        self.w, self.h = w, h\n\n    def area(self):\n        return self.w * self.h\n\nshapes = [Sq({a}), Rect({a}, {b}), Shape()]\nprint(sum(s.area() for s in shapes))")
    return out(code, why="Polimorfizm: eyni area() çağırışı obyektin real sinfinə görə fərqli işləyir.")


def m_private(r):
    a, b = r.randint(100, 500), r.randint(10, 99)
    code = (f"class Account:\n    def __init__(self, balance):\n        self.__balance = balance\n\n    def withdraw(self, x):\n        if x <= self.__balance:\n            self.__balance -= x\n            return True\n        return False\n\n"
            f"    @property\n    def balance(self):\n        return self.__balance\n\nacc = Account({a})\nok1 = acc.withdraw({b})\nok2 = acc.withdraw({a})\nprint(acc.balance, ok1, ok2, hasattr(acc, \"__balance\"))")
    return out(code, why="__ ilə başlayan atributların adı dəyişdirilir (name mangling): xaricdən __balance kimi görünmür.")


def m_property(r):
    v = r.choice([-5, 0, 12, 150, 37])
    code = (f"class Temp:\n    def __init__(self):\n        self._c = 0\n\n    @property\n    def c(self):\n        return self._c\n\n    @c.setter\n    def c(self, value):\n        self._c = max(-50, min(100, value))\n\n"
            f"t = Temp()\nt.c = {v}\nt.c = t.c * 2\nprint(t.c)")
    return out(code, why="Setter dəyəri yoxlayır və -50..100 aralığına məhdudlaşdırır.")


def m_eq(r):
    a, b = r.randint(1, 9), r.randint(1, 9)
    k = r.randint(0, 1)
    eq = "    def __eq__(self, other):\n        return self.x == other.x and self.y == other.y\n\n" if k else ""
    code = (f"class P:\n    def __init__(self, x, y):\n        self.x, self.y = x, y\n\n{eq}p = P({a}, {b})\nq = P({a}, {b})\nprint(p == q, p is q)")
    return out(code, extra=["True True", "True False", "False False", "False True"], why="__eq__ təyin edilməyibsə, == obyektlərin eyni olub-olmadığını (is kimi) yoxlayır.")


def m_abstract(r):
    a = r.randint(2, 9)
    code = (f"from abc import ABC, abstractmethod\n\nclass Shape(ABC):\n    @abstractmethod\n    def area(self):\n        pass\n\n    def describe(self):\n        return f\"S{{self.area()}}\"\n\n"
            f"class Sq(Shape):\n    def __init__(self, s):\n        self.s = s\n\n    def area(self):\n        return self.s ** 2\n\ntry:\n    Shape()\n    r1 = \"yaradıldı\"\nexcept TypeError:\n    r1 = \"xəta\"\nprint(r1, Sq({a}).describe())")
    return out(code, why="Abstrakt sinifdən obyekt yaratmaq olmaz; alt sinif bütün abstrakt metodları reallaşdırmalıdır.")


def m_java_poly(r):
    a, b = r.randint(1, 9), r.randint(1, 9)
    code = (f"class Pet {{\n    int legs = {a};\n    String sound() {{ return \"...\"; }}\n    String info() {{ return sound() + legs; }}\n}}\n\n"
            f"class Cat extends Pet {{\n    int legs = {b};\n    String sound() {{ return \"Miyav\"; }}\n}}\n\n"
            f"public class Main {{\n    public static void main(String[] args) {{\n        Pet x = new Cat();\n        System.out.println(x.info() + \" \" + x.legs);\n    }}\n}}")
    return out(code, lang="java", extra=[f"Miyav{b} {b}", f"...{a} {a}", f"Miyav{a} {b}", f"Miyav{b} {a}", f"Miyav{a} {a}"],
               why="Java-da metodlar dinamik (obyektin real tipinə görə), sahələr isə statik (dəyişənin tipinə görə) seçilir.")


def mf_super(r):
    a, b = r.randint(1, 9), r.randint(1, 9)
    code = (f"class Base:\n    def __init__(self):\n        self.items = [{a}]\n\nclass Child(Base):\n    def __init__(self):\n        ___\n        self.items.append({b})\n\nprint(Child().items)")
    return fill(code, ["super().__init__()", "Base()", "self.items = []", "pass", "super()"], ask="Proqramın «{out}» çap etməsi üçün ___ yerinə nə yazılmalıdır?")


def mo_sum_area(r):
    a, b, c = r.randint(2, 9), r.randint(2, 9), r.randint(2, 9)
    code = (f"class Shape:\n    def area(self):\n        return 1\n\nclass Sq(Shape):\n    def __init__(self, s):\n        self.s = s\n\n    def area(self):\n        return self.s * self.s\n\n"
            f"class Big(Sq):\n    def area(self):\n        return super().area() + {c}\n\nprint(sum(x.area() for x in [Sq({a}), Big({b}), Shape()]))")
    return out(code)


# ======================= İRƏLİ =======================
def a_mro(r):
    k = r.randint(0, 2)
    code = ("class A:\n    def who(self):\n        return \"A\"\n\nclass B(A):\n    def who(self):\n        return \"B\" + super().who()\n\n"
            "class C(A):\n    def who(self):\n        return \"C\" + super().who()\n\n" +
            ["class D(B, C):\n    pass\n\nprint(D().who())", "class D(C, B):\n    def who(self):\n        return \"D\" + super().who()\n\nprint(D().who())",
             "class D(B, C):\n    pass\n\nprint(\"\".join(k.__name__ for k in D.__mro__[:-1]))"][k])
    return out(code, extra=["BA", "BCA", "CBA", "DCBA", "DBCA", "DBA", "BCDA", "DBCA"], why="Çoxsaylı varislikdə super() MRO (C3 xətti sıralama) üzrə növbəti sinfə müraciət edir.")


def a_classmethod(r):
    a = r.randint(1, 5)
    code = (f"class Shape:\n    count = 0\n\n    def __init__(self):\n        type(self).count += {a}\n\n    @classmethod\n    def make(cls):\n        return cls()\n\n"
            f"class Sq(Shape):\n    count = 0\n\nShape.make()\nSq.make()\nSq.make()\nprint(Shape.count, Sq.count)")
    return out(code, why="type(self) obyektin real sinfidir; cls() isə metodun çağırıldığı sinfin obyektini yaradır.")


def a_dunder(r):
    a, b, c = r.randint(1, 9), r.randint(1, 9), r.randint(2, 4)
    code = (f"class V:\n    def __init__(self, x, y):\n        self.x, self.y = x, y\n\n    def __add__(self, o):\n        return V(self.x + o.x, self.y + o.y)\n\n    def __mul__(self, k):\n        return V(self.x * k, self.y * k)\n\n"
            f"    def __len__(self):\n        return abs(self.x) + abs(self.y)\n\n    def __repr__(self):\n        return f\"V({{self.x}},{{self.y}})\"\n\nv = (V({a}, {b}) + V(1, -1)) * {c}\nprint(v, len(v))")
    return out(code, why="Xüsusi (dunder) metodlar operatorların (+, *) və daxili funksiyaların (len) davranışını təyin edir.")


def a_composition(r):
    a, b = r.randint(2, 9), r.randint(2, 9)
    code = (f"class Engine:\n    def __init__(self, hp):\n        self.hp = hp\n\n    def start(self):\n        return f\"E{{self.hp}}\"\n\nclass Car:\n    def __init__(self, hp):\n        self.engine = Engine(hp)\n\n"
            f"    def start(self):\n        return self.engine.start() + \"-ok\"\n\ncars = [Car({a * 10}), Car({b * 10})]\ncars[1].engine = cars[0].engine\ncars[0].engine.hp += 5\nprint(cars[0].start(), cars[1].start())")
    return out(code, why="Kompozisiya: obyekt başqa obyekti saxlayır; eyni Engine obyektini iki maşın paylaşanda dəyişiklik hər ikisində görünür.")


def a_singleton(r):
    n = r.randint(2, 4)
    code = (f"class Config:\n    _inst = None\n\n    def __new__(cls):\n        if cls._inst is None:\n            cls._inst = super().__new__(cls)\n            cls._inst.calls = 0\n        cls._inst.calls += 1\n        return cls._inst\n\n"
            f"objs = [Config() for _ in range({n})]\nprint(objs[0].calls, objs[0] is objs[-1], len({{id(o) for o in objs}}))")
    return out(code, why="Singleton şablonu: sinif yalnız bir obyekt yaradır və hər dəfə onu qaytarır.")


def a_java_overload(r):
    a = r.randint(1, 9)
    args = r.sample([f"{a}", f"{a}L", f"{a}.0", f"(short) {a}", f"'x'", f"\"{a}\""], 3)
    code = ("public class Main {\n    static String pick(int x) { return \"int\"; }\n    static String pick(long x) { return \"long\"; }\n    static String pick(double x) { return \"double\"; }\n"
            f"    static String pick(Object x) {{ return \"Object\"; }}\n\n    public static void main(String[] args) {{\n        System.out.println(pick({args[0]}) + \" \" + pick({args[1]}) + \" \" + pick({args[2]}));\n    }}\n}}")
    return out(code, lang="java", why="Overloading: kompilyator arqumentin tipinə ən uyğun metodu kompilyasiya zamanı seçir.")


def a_java_static_dispatch(r):
    code = ("class Parent {\n    static String s() { return \"Ps\"; }\n    String d() { return \"Pd\"; }\n}\n\nclass Kid extends Parent {\n    static String s() { return \"Ks\"; }\n    String d() { return \"Kd\"; }\n}\n\n"
            "public class Main {\n    public static void main(String[] args) {\n        Parent x = new Kid();\n        System.out.println(x.s() + x.d());\n    }\n}")
    return out(code, lang="java", extra=["PsPd", "KsKd", "PsKd", "KsPd", "PdPs"], why="Statik metodlar override olunmur (gizlədilir) və dəyişənin tipinə görə seçilir.")


def a_descriptor(r):
    a, b = r.randint(1, 9), r.randint(1, 9)
    code = (f"class Base:\n    def __init__(self):\n        self.setup()\n\n    def setup(self):\n        self.v = {a}\n\nclass Child(Base):\n    def __init__(self):\n        self.v = {b}\n        super().__init__()\n\n"
            f"    def setup(self):\n        self.v = self.v * 10\n\nprint(Child().v)")
    return out(code, why="Valideyn konstruktoru override olunmuş setup()-u çağırır — alt sinfin versiyası işləyir.")


def af_kw(r):
    code = "from abc import ABC, abstractmethod\n\nclass Shape(ABC):\n    @___\n    def area(self):\n        pass\n\nclass Sq(Shape):\n    pass\n\ntry:\n    Sq()\n    print(\"ok\")\nexcept TypeError:\n    print(\"abstrakt\")"
    return fill(code, ["abstractmethod", "staticmethod", "classmethod", "property", "dataclass"], ask="Proqramın «{out}» çap etməsi üçün ___ yerinə hansı dekorator yazılmalıdır?")


BEGIN_C = [("obj", b_object), ("two", b_two_objects), ("ca", b_class_attr), ("inh", b_inherit), ("str", b_str), ("fself", bf_self)]
BEGIN_O = [("obj", b_object), ("ca", b_class_attr), ("acc", bo_counter), ("inh", b_inherit)]
MID_C = [("super", m_super), ("poly", m_poly), ("priv", m_private), ("prop", m_property), ("eq", m_eq), ("abs", m_abstract), ("jp", m_java_poly), ("fsup", mf_super)]
MID_O = [("poly", m_poly), ("prop", m_property), ("area", mo_sum_area), ("super", m_super), ("priv", m_private)]
ADV_C = [("mro", a_mro), ("cm", a_classmethod), ("dund", a_dunder), ("comp", a_composition), ("single", a_singleton), ("jo", a_java_overload),
         ("jsd", a_java_static_dispatch), ("desc", a_descriptor), ("fkw", af_kw)]
ADV_O = [("cm", a_classmethod), ("dund", a_dunder), ("comp", a_composition), ("single", a_singleton), ("desc", a_descriptor), ("area", mo_sum_area), ("mro", a_mro)]

K_BEGIN = mcqs([
    ("OOP-nin dörd əsas prinsipi hansılardır?", "inkapsulyasiya, varislik, polimorfizm, abstraksiya", ["dövr, şərt, funksiya, dəyişən", "sinif, obyekt, metod, atribut", "kompilyasiya, interpretasiya, test, debaq", "massiv, siyahı, lüğət, çoxluq"]),
    ("Sinif (class) nədir?", "obyektlərin yaradılması üçün şablon (plan)", ["konkret obyekt", "funksiya", "dəyişən tipi olmayan məlumat", "proqramın icra nöqtəsi"]),
    ("Obyekt nədir?", "sinfin konkret nümunəsi (instance)", ["sinfin adı", "metodun nəticəsi", "modul", "şərh"]),
    ("Konstruktorun vəzifəsi nədir?", "obyekt yaradılanda onu ilkin vəziyyətə gətirmək", ["obyekti silmək", "sinfi idxal etmək", "metodları gizlətmək", "proqramı dayandırmaq"]),
    ("Inkapsulyasiya nə deməkdir?", "məlumatı və onunla işləyən metodları birləşdirib daxili vəziyyəti xaricdən gizlətmək", ["bir sinifdən başqasının törəməsi", "eyni metodun fərqli davranışı", "kodun kopyalanması", "proqramın sürətləndirilməsi"]),
    ("Varislik (inheritance) nə deməkdir?", "yeni sinfin mövcud sinfin xüsusiyyətlərini və metodlarını alması", ["obyektin silinməsi", "metodun gizlədilməsi", "dəyişənin sabit edilməsi", "sinfin iki dəfə yaradılması"]),
    ("Python-da metodun ilk parametri adətən necə adlanır?", "self", ["this", "me", "cls həmişə", "object"]),
    ("Atribut (sahə) nədir?", "obyektə aid məlumat (dəyişən)", ["obyektin metodu", "sinfin adı", "funksiyanın nəticəsi", "proqramın faylı"]),
])
K_MID = mcqs([
    ("Polimorfizm nə deməkdir?", "eyni interfeysin (metodun) müxtəlif siniflərdə fərqli davranması", ["sinfin bir neçə konstruktoru olması", "obyektin gizlədilməsi", "dəyişənin tipinin dəyişməsi", "metodun silinməsi"]),
    ("Overloading ilə overriding arasındakı fərq nədir?", "overloading — eyni adlı, fərqli parametrli metodlar; overriding — alt sinifdə valideyn metodunun yenidən təyini", ["fərq yoxdur", "overriding — eyni sinifdə fərqli parametrlər", "overloading yalnız konstruktorlar üçündür", "overriding statik metodlara aiddir"]),
    ("Abstrakt sinif nədir?", "birbaşa obyekti yaradılmayan və alt siniflər üçün baza rolunu oynayan sinif", ["metodsuz sinif", "yalnız statik sahəli sinif", "gizli sinif", "son (final) sinif"]),
    ("Interfeys nəyi təyin edir?", "sinfin reallaşdırmalı olduğu metodlar müqaviləsini", ["sinfin bütün sahələrini", "obyektin yaddaş ünvanını", "proqramın qrafik görünüşünü", "verilənlər bazasını"]),
    ("Kompozisiya ilə varislik arasındakı fərq nədir?", "kompozisiya «...-ə malikdir» (has-a), varislik «...-dir» (is-a) əlaqəsidir", ["fərq yoxdur", "kompozisiya yalnız Java-da var", "varislik obyektləri birləşdirir", "kompozisiya sinfi silir"]),
    ("Getter və setter metodları nə üçündür?", "atributlara nəzarətli giriş və dəyişiklik üçün", ["obyekti silmək üçün", "sinfi kopyalamaq üçün", "metodları gizlətmək üçün", "proqramı sürətləndirmək üçün"]),
    ("Statik metod nədir?", "obyektə yox, sinfə aid olan və obyekt yaratmadan çağırılan metod", ["yalnız bir dəfə çağırılan metod", "dəyişdirilə bilməyən metod", "gizli metod", "konstruktor"]),
    ("protected giriş səviyyəsi (Java) nə deməkdir?", "üzv sinfin özündə, alt siniflərdə və eyni paketdə görünür", ["yalnız sinfin özündə", "hər yerdə", "yalnız eyni faylda", "heç yerdə"]),
])
K_ADV = mcqs([
    ("SOLID prinsiplərindən «S» nəyi bildirir?", "Single Responsibility — sinfin yalnız bir dəyişmə səbəbi olmalıdır", ["Static Methods — statik metodlardan istifadə", "Simple Code — sadə kod", "Secure Objects — təhlükəsiz obyektlər", "Shared State — ümumi vəziyyət"]),
    ("Open/Closed prinsipi nə deyir?", "kod genişlənməyə açıq, dəyişdirilməyə qapalı olmalıdır", ["bütün siniflər açıq (public) olmalıdır", "fayllar bağlanmalıdır", "metodlar gizli olmalıdır", "siniflər final olmalıdır"]),
    ("Liskov əvəzləmə prinsipi nə tələb edir?", "alt sinfin obyekti valideyn sinfin obyekti yerinə proqramı pozmadan istifadə oluna bilməlidir", ["alt siniflər valideyn metodlarını silməlidir", "hər sinfin bir alt sinfi olmalıdır", "siniflər eyni adda olmalıdır", "obyektlər kopyalanmalıdır"]),
    ("Dependency Inversion prinsipi nə deyir?", "yüksək səviyyəli modullar konkret siniflərdən deyil, abstraksiyalardan asılı olmalıdır", ["asılılıqlar ləğv edilməlidir", "aşağı səviyyəli modullar yüksəklərdən asılıdır", "bütün siniflər bir-birindən asılı olmalıdır", "asılılıqlar qlobal dəyişənlərdə saxlanmalıdır"]),
    ("Factory (fabrik) dizayn şablonunun məqsədi nədir?", "obyekt yaratma məntiqini müştəri kodundan ayırmaq", ["obyektləri silmək", "yalnız bir obyekt yaratmaq", "obyektləri kopyalamaq", "metodları gizlətmək"]),
    ("Observer (müşahidəçi) şablonu nə üçündür?", "obyektin vəziyyəti dəyişəndə ona abunə olanları avtomatik xəbərdar etmək", ["obyekti bir dəfə yaratmaq", "interfeysi uyğunlaşdırmaq", "alqoritmi seçmək", "obyekti klonlamaq"]),
    ("Strategy şablonu nə edir?", "alqoritmləri ayrıca siniflərə ayırıb icra zamanı dəyişməyə imkan verir", ["yalnız bir obyekt yaradır", "obyektləri ağac şəklində qurur", "obyekti proxy ilə əhatə edir", "obyekti dondurur"]),
    ("«Varislik yerinə kompozisiyaya üstünlük ver» tövsiyəsinin əsas səbəbi nədir?", "daha çevik və az bağlı (loosely coupled) dizayn", ["kompozisiya daha sürətlidir", "varislik bütün dillərdə qadağandır", "kompozisiya yaddaşa qənaət edir həmişə", "varislik polimorfizmi pozur"]),
])
BEGIN_C += K_BEGIN
MID_C += K_MID
ADV_C += K_ADV
LEVELS = {"beginner": (BEGIN_C, BEGIN_O), "intermediate": (MID_C, MID_O), "advanced": (ADV_C, ADV_O)}
