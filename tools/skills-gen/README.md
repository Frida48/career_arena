# Bacarıq testləri: generator və yoxlama

10 trek: Python, JavaScript, Java, C++, C#, SQL, HTML, CSS, Məntiq, Analitik düşünmə.
Hər trek: 3 səviyyə (başlanğıc, orta, irəli) × 5 quiz × 20 sual = 300 sual; cəmi 3000 sual.

| Səviyyə | Qapalı (5 variant) | Açıq (cavab yazılır) |
| --- | --- | --- |
| Başlanğıc | 15 | 5 |
| Orta | 15 | 5 |
| İrəli | 10 | 10 |

Nəticə: `src/data/skills/<trek>.json`, yükləyici: `src/data/skills/index.ts`.

## Cavabların düzgünlüyü necə təmin olunur

- **Kod sualları** (Python, JavaScript, Java, C++, SQL): cavab proqramı həqiqətən işə salmaqla alınır
  (python3, Node.js, javac/java, g++ -std=c++17; SQL həm SQLite-da, həm PostgreSQL-də — nəticələr fərqlidirsə sual atılır).
  Səhv variantlar dəyişdirilmiş proqramların real çıxışlarıdır; proqram yalnız bir çıxış verdiyi üçün düzgün variant təkdir.
- **Boşluq doldurma**: 5 variantın hər biri yerinə qoyulub proqram işə salınır — hədəf çıxışı yalnız biri verməlidir.
  Açıq boşluq suallarında bütün alternativ qiymətlər yoxlanır.
- **C#**: hər şablonun eyni semantikalı Java əkizi var, cavab ondan alınır. Çapda bool və tam qiymətli double işlənmir
  (C# və Java onları fərqli çap edir); C#-a xas semantika (struct surəti, ref/out, `new` ilə gizlətmə, LINQ) əkizdə açıq modelləşdirilir.
- **HTML/CSS**: hesablanan suallar standart qaydalarla (`html.unescape`, `urljoin`, forma göndərmə qaydaları, spesifiklik,
  qutu modeli, flex/grid paylanması, margin birləşməsi) hesablanır.
- **Məntiq**: doğruluq cədvəlləri və ekvivalentlik bütün dəyər dəstləri ilə, cəngavər–yalançı və sıralama tapmacaları bütün
  variantlarla yoxlanır (yalnız tək həlli olanlar saxlanılır), sillogizmlər Venn modelləri ilə yoxlanır.
- **Analitik düşünmə**: hesablamalar `Fraction` ilə dəqiq aparılır; kombinatorika və ehtimal tam sayma ilə.
- Bilik sualları əl ilə yazılıb və yoxlanıb.

## İşə salmaq

```bash
python3 gen.py            # bütün treklər (və ya: python3 gen.py python sql)
python3 verify.py         # müstəqil yoxlama
```

`verify.py` strukturu yoxlayır və bütün kod suallarını generatordan asılı olmayaraq yenidən icra edir:
hər proqram ayrıca prosesdə (C++ ayrıca kompilyasiya ilə) işə salınır, açarla müqayisə olunur.

Fayllar: `skcore.py` (quiz quruluşu), `runners.py` (toplu icraçılar), `t_<trek>.py` (şablonlar və bilik sualları).
