# Sual bankının generatoru

`src/data/questions/grade{9,10,11}-{math,az,en}.json` faylları bu qovluqdakı skriptlərlə yaradılır. Bütün suallar orijinaldır. Riyaziyyatda 9 və 11-ci sinif yalnız çətin, 10-cu sinif orta və çətin suallardan ibarətdir; 11-ci sinif sualları çoxaddımlıdır.

Quruluş: **sinif → mövzu → 4 quiz × 20 sual** (Azərbaycan və İngilis dili: **4 quiz × 30 sual**). İstisna Reading-dir: **11 quiz × 8 sual**, hər quiz bir mətn.

Quiz 1–3 (Reading-də 1–10) əsas generatorlarla, **Quiz 4** (Reading-də 11) `q_extra.py` ilə yaradılıb: eyni şablonlar yeni seed ilə
işə salınır və əvvəlki bütün suallar istisna olunur (riyaziyyatda eyni mətn, dil fənlərində eyni şərt + eyni variantlar və ya
eyni şərt + eyni düzgün cavab bir daha işlənmir). Material çatmayan mövzulara `az_extra.py`-da yeni əl ilə işarələnmiş
cümlələr (frazeologizmlər, 11-ci sinif mürəkkəb cümlələri), `en_read_extra.py`-da hər sinif üçün yeni mətn əlavə olunub.

| Fayl | Nə edir |
| --- | --- |
| `q_math.py` | Riyaziyyat: `m_num.py` (ədədlər), `m_alg.py` (cəbr, ardıcıllıqlar), `m_geo.py` (həndəsə + çertyojlar), `m_stat.py` (statistika, ehtimal) şablonlarını yığır |
| `mbuild.py`, `mx.py` | Riyaziyyat qurucusu: hər cavab müstəqil üsulla (`chk`) yoxlanır, oxşar variantlar, siniflər arasında unikal mətn |
| `svg.py` | Həndəsə çertyojları (real koordinatlardan, `currentColor`) |
| `q_az.py` | Azərbaycan dili, 18 mövzu × 90 sual (3 × 30): `az_phon.py` (fonetik təhlil, transkripsiyadan yazılış), `az_lex.py` (sinonim/antonim/omonim, frazeologizm), `az_pos.py` (11 nitq hissəsi), `az_synt.py` (cümlə üzvləri, mürəkkəb cümlə, durğu işarələri) |
| `az_corpus.py` | İşarələnmiş cümlə korpusu (hər sinif ayrı): nitq hissəsi, növ, hal, cümlə üzvü |
| `az_forms.py`, `az_morph.py` | İsim (mənsubiyyət + hal) və feil (zaman, şəxs, inkar) formaları — qaydalarla |
| `azbuild.py` | Azərbaycan dili qurucusu: şərt 5 variantda yenidən yoxlanır, düz bir variant doğru olmalıdır |
| `q_en.py` | İngilis dili: 13 mövzu × 90 sual (3 × 30) + Reading (10 mətn × 8 sual) |
| `en_core.py` | Boşluqlu bəndlər (`Gap`: düzgün forma + yalnız şübhəsiz səhv formalar) və çoxtələbli şablonlar: bir neçə boşluq, düzgün cümlə, iki cümləlik variant |
| `en_gram.py`, `en_vocab.py` | Grammar (10 mövzu) və Vocabulary (söz yaradıcılığı, frazal feillər, önlüklər) bəndləri, səviyyələrlə (9: 1–2, 10: 1–3, 11: 2–3) |
| `en_passages.py`, `en_read9.py`, `en_read10.py`, `en_read11.py` | Reading mətnləri (hər sinif üçün 10 mətn × 8 sual) |
| `quiz.py` | Ümumi çərçivə: 60 unikal sual → 3 quiz (çətinlik qarışıq paylanır) |
| `common.py` | Formatlama, variantların qarışdırılması, Azərbaycan şəkilçiləri (3-cü, 6-cı, 2-yə…) |
| `q_extra.py`, `az_extra.py`, `en_read_extra.py` | Əlavə Quiz 4 (Reading: Quiz 11): yeni seed, əvvəlki suallar istisna; əlavə material |
| `validate.py` | Say, unikal id, 5 fərqli variant, cavab indeksi, çətinlik, təkrarlar; əlavə quizin əvvəlki suallarla təkrarsızlığı |

```bash
cd tools/question-gen
python3 q_extra.py     # Quiz 4 (əsas quizlərə toxunmur; təkrar işə salınanda əvvəlki Quiz 4-ü əvəz edir)
python3 validate.py
```

Python 3.10+ lazımdır, əlavə paket tələb olunmur. Generatorlar sabit `seed` ilə işləyir, ona görə hər dəfə eyni suallar çıxır. Əsas quizlər dərc olunub — `q_math.py`, `q_az.py`, `q_en.py` yenidən işə salınmamalıdır.

## Sual formatı

```json
{ "grade": 10, "subject": "math", "topics": [ { "topicId": "alg-quad", "quizzes": [[ { "id": "...", "difficulty": "hard", "text": "...", "type": "single", "options": ["…5 variant…"], "correctIndex": 2, "explanation": "..." } ]] } ] }
```

- `type: "single"` — `options` (5 variant) və `correctIndex` (0–4)
- `type: "open"` — `answer` (rəqəm və ya ifadə, mətn kimi)
- Reading suallarında `passage` sahəsi var.
- Həndəsə suallarında `image` (SVG mətni) ola bilər.

Mövzu id-ləri `src/data/catalog.ts`-dəki ilə eynidir. Loader: `src/data/questions/index.ts`.
