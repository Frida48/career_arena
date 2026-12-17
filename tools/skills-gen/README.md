# Bacarıq testləri: generator və yoxlama

22 trek, cəmi 9600 sual. Hər trek: 3 səviyyə (başlanğıc, orta, irəli) × 5 quiz × 20 sual = 300 sual.

- Python, JavaScript, Java, C++, C#, SQL, HTML, CSS, Məntiq, Analitik düşünmə — iki dəst: `<trek>.json` və `<trek>-2.json` (6000 sual).
  2-ci dəst yaradılarkən 1-ci dəstin bütün sualları istisna olunur.
- Go, Rust, PHP, TypeScript, Verilənlər strukturu və alqoritmlər (`dsa`), OOP (`oop`), Git, Linux, Şəbəkələr (`network`),
  Docker, Excel, Cloud və DevOps (`devops`) — bir dəst: `<trek>.json` (3600 sual).

Treklər iki bölməyə ayrılır (JSON-da `category`): `languages` — Proqramlaşdırma dilləri (Python, JavaScript, TypeScript,
Java, C++, C#, Go, Rust, PHP, SQL, HTML, CSS) və `it` — İT bacarıqları (DSA, OOP, Git, Linux, Şəbəkələr, Docker,
Cloud və DevOps, Excel, Məntiq, Analitik düşünmə). Bölgü `gen.py`-dakı `LANGUAGES` siyahısı ilə təyin olunur.

Heç bir sual nə trek daxilində, nə də treklər arasında təkrarlanmır (`verify.py` bunu yoxlayır).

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
- **Go, Rust, PHP, TypeScript**: proqramlar real kompilyator/interpretatorla icra olunur (go, rustc, php, tsc --strict + node).
  TypeScript-də tip xətası verən variant «kompilyasiya olunmur» sayılır.
- **Verilənlər strukturu, OOP**: Python (və bir neçə Java) proqramları real icra olunur.
- **Git, Linux**: əmrlər ardıcıllığı təmiz müvəqqəti qovluqda real bash və git ilə icra olunur (sabit istifadəçi, tarix, `main` filialı).
- **Excel**: cədvəl və düstur faylı yaradılır, LibreOffice Calc ilə yenidən hesablanır; yalnız Excel və Calc-da eyni işləyən
  standart funksiyalar işlənir. Düsturun kopyalanması (nisbi/mütləq istinad) qaydaya görə hesablanır.
- **Şəbəkələr**: alt şəbəkə hesablamaları Python `ipaddress` modulu ilə.
- **Docker, Cloud və DevOps**: port/volume xəritələnməsi, image teqi, ENTRYPOINT/CMD birləşməsi (nəticə real `echo` ilə), WORKDIR yolu,
  konteyner vəziyyətləri, cron (dəqiqə-dəqiqə tam sayma), SemVer aralıqları, SLA, rolling update, HPA, xəta büdcəsi və s.
  sənədləşdirilmiş qaydaların modeli ilə hesablanır. Docker/Kubernetes burada işə salınmır.
- Bilik sualları əl ilə yazılıb və yoxlanıb.

## İşə salmaq

```bash
python3 gen.py go excel   # 1-ci dəst, göstərilən treklər
python3 gen.py --set=2    # 2-ci dəst (1-ci dəstin sualları istisna olunur)
python3 verify.py         # müstəqil yoxlama
```

`verify.py` strukturu yoxlayır və bütün kod suallarını generatordan asılı olmayaraq yenidən icra edir:
Python/JS/Java/C++ proqramları ayrıca prosesdə, Go/Rust/PHP/TS/bash/Excel isə `runners.py`-dakı icraçılarla
yenidən işə salınır (Excel üçün cədvəl göstərilən koddan bərpa olunur), nəticə açarla müqayisə olunur.

Fayllar: `skcore.py` (quiz quruluşu), `runners.py` (toplu icraçılar), `t_<trek>.py` (şablonlar və bilik sualları;
`LEVELS2` — 2-ci dəst üçün əlavə şablonlar və yeni bilik sualları).

Qeyd: dərc olunmuş dəstlər yenidən yaradılmamalıdır — şablonlar dəyişdiyi üçün suallar dəyişər.
