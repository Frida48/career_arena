import type { CatalogTopic, Difficulty, Grade, Section, SubjectId } from '../types';

/**
 * Bölmələr: Fənn → Bölmə → Mövzu. Bölmə və mövzular hər sinif (9, 10, 11) üçün eynidir, suallar isə
 * sinfə görə fərqlənir (src/data/questions). Riyaziyyatda hər mövzuda 4 quiz × 20 sual,
 * Azərbaycan və İngilis dilində 4 quiz × 30 sual var; Reading bölməsi
 * mövzulara bölünmür — orada 11 quiz × 8 sual (hər quiz bir mətn).
 */
export const SECTIONS: Section[] = [
  {
    id: 'math-num',
    subjectId: 'math',
    name: 'Ədədlər və hesablama',
    description: 'Həqiqi ədədlər, kəsrlər, qüvvət, modul və faizlər.',
  },
  {
    id: 'math-alg',
    subjectId: 'math',
    name: 'Cəbr',
    description: 'Tənliklər, tənliklər sistemi, kvadrat tənliklər, ardıcıllıqlar və funksiyalar.',
  },
  {
    id: 'math-geo',
    subjectId: 'math',
    name: 'Həndəsə',
    description: 'Üçbucaqlar, çoxbucaqlılar, çevrə və triqonometriya.',
  },
  {
    id: 'math-stat',
    subjectId: 'math',
    name: 'Statistika və ehtimal',
    description: 'Orta qiymət, moda, dispersiya və ehtimal nəzəriyyəsi (11-ci sinifdə yalnız ehtimal).',
  },
  {
    id: 'aze-phon',
    subjectId: 'aze',
    name: 'Fonetika və orfoqrafiya',
    description: 'Fonetik təhlil, səs və hərf; tələffüzə görə sözlərin düzgün yazılışı.',
  },
  {
    id: 'aze-lex',
    subjectId: 'aze',
    name: 'Leksika',
    description: 'Sinonim, antonim, omonim və frazeoloji birləşmələr — cümlə daxilində.',
  },
  {
    id: 'aze-main',
    subjectId: 'aze',
    name: 'Əsas nitq hissələri',
    description: 'İsim, sifət, say, əvəzlik, feil və zərf.',
  },
  {
    id: 'aze-aux',
    subjectId: 'aze',
    name: 'Köməkçi nitq hissələri',
    description: 'Qoşma, bağlayıcı, ədat, modal sözlər və nida.',
  },
  {
    id: 'aze-synt',
    subjectId: 'aze',
    name: 'Sintaksis',
    description: 'Cümlə üzvləri, sadə və mürəkkəb cümlələrin təhlili.',
  },
  {
    id: 'aze-punc',
    subjectId: 'aze',
    name: 'Durğu işarələri',
    description: 'Sadə və mürəkkəb cümlədə vergül, nöqtə, sual və nida işarələri.',
  },
  {
    id: 'eng-gram',
    subjectId: 'eng',
    name: 'Grammar',
    description:
      'Zamanlar, şərt cümlələri, məchul növ, artikllar, miqdar bildirən sözlər, isim, sifət, əvəzlik, say və zərf.',
  },
  {
    id: 'eng-vocab',
    subjectId: 'eng',
    name: 'Vocabulary',
    description: 'Söz yaradıcılığı, frazal feillər, önlüklər və önlüklü ifadələr.',
  },
  {
    id: 'eng-read',
    subjectId: 'eng',
    name: 'Reading',
    description:
      'Hər quiz bir orijinal mətn və ona aid 8 sual: əsas fikir, detallar, söz mənası, nəticə çıxarma.',
    directQuizzes: true,
  },
];

const t = (
  id: string,
  subjectId: SubjectId,
  sectionId: string,
  name: string,
  difficulty: Difficulty,
  questionCount: number,
  mastery: number,
  grades?: Grade[],
): CatalogTopic => ({ id, subjectId, sectionId, name, difficulty, questionCount, mastery, grades });

export const CATALOG_TOPICS: CatalogTopic[] = [
  // Riyaziyyat · Ədədlər
  t('num-real', 'math', 'math-num', 'Həqiqi ədədlər', 'medium', 80, 88),
  t('num-frac', 'math', 'math-num', 'Kəsrlər', 'medium', 80, 81),
  t('num-pow', 'math', 'math-num', 'Dərəcə və qüvvət', 'medium', 80, 72),
  t('num-abs', 'math', 'math-num', 'Mütləq qiymət (Modul)', 'medium', 80, 66),
  t('num-pct', 'math', 'math-num', 'Faizlər', 'medium', 80, 62),
  // Riyaziyyat · Cəbr
  t('alg-eq', 'math', 'math-alg', 'Tənliklər', 'medium', 80, 84),
  t('alg-sys', 'math', 'math-alg', 'Tənliklər sistemi', 'medium', 80, 54),
  t('alg-quad', 'math', 'math-alg', 'Kvadrat tənliklər', 'medium', 80, 70),
  t('alg-prog', 'math', 'math-alg', 'Ardıcıllıqlar', 'hard', 80, 47),
  t('alg-func', 'math', 'math-alg', 'Funksiyalar', 'medium', 80, 76),
  // Riyaziyyat · Həndəsə
  t('geo-basic', 'math', 'math-geo', 'Üçbucaqlar və bucaqlar', 'medium', 80, 68),
  t('geo-poly', 'math', 'math-geo', 'Çoxbucaqlılar', 'medium', 80, 73),
  t('geo-circle', 'math', 'math-geo', 'Çevrə və dairə', 'hard', 80, 58),
  t('geo-trig', 'math', 'math-geo', 'Trigonometriya', 'hard', 80, 51),
  // Riyaziyyat · Statistika
  t('stat-avg', 'math', 'math-stat', 'Orta qiymət və moda', 'medium', 80, 90, [9, 10]),
  t('stat-prob', 'math', 'math-stat', 'Ehtimal nəzəriyyəsi', 'hard', 80, 64),
  // Azərbaycan dili
  t('aze-sound', 'aze', 'aze-phon', 'Səs və hərf (fonetik təhlil)', 'hard', 120, 86),
  t('aze-orth', 'aze', 'aze-phon', 'Orfoqrafiya qaydaları', 'hard', 120, 71),
  t('aze-syn', 'aze', 'aze-lex', 'Sinonim, antonim və omonim', 'hard', 120, 84),
  t('aze-idiom', 'aze', 'aze-lex', 'Frazeoloji birləşmələr', 'hard', 120, 55),
  // Azərbaycan dili · Əsas nitq hissələri
  t('aze-isim', 'aze', 'aze-main', 'İsim', 'hard', 120, 80),
  t('aze-sifet', 'aze', 'aze-main', 'Sifət', 'hard', 120, 74),
  t('aze-say', 'aze', 'aze-main', 'Say', 'hard', 120, 70),
  t('aze-evez', 'aze', 'aze-main', 'Əvəzlik', 'hard', 120, 66),
  t('aze-feil', 'aze', 'aze-main', 'Feil', 'hard', 120, 52),
  t('aze-zerf', 'aze', 'aze-main', 'Zərf', 'hard', 120, 61),
  // Azərbaycan dili · Köməkçi nitq hissələri
  t('aze-qosma', 'aze', 'aze-aux', 'Qoşma', 'hard', 120, 64),
  t('aze-bag', 'aze', 'aze-aux', 'Bağlayıcı', 'hard', 120, 67),
  t('aze-edat', 'aze', 'aze-aux', 'Ədat', 'hard', 120, 58),
  t('aze-modal', 'aze', 'aze-aux', 'Modal sözlər', 'hard', 120, 63),
  t('aze-nida', 'aze', 'aze-aux', 'Nida', 'hard', 120, 72),
  // Azərbaycan dili · Sintaksis və durğu işarələri
  t('aze-member', 'aze', 'aze-synt', 'Cümlənin üzvləri', 'hard', 120, 69),
  t('aze-complex', 'aze', 'aze-synt', 'Mürəkkəb cümlələr', 'hard', 120, 49),
  t('aze-punct', 'aze', 'aze-punc', 'Durğu işarələri', 'hard', 120, 57),
  // English
  t('eng-tense', 'eng', 'eng-gram', 'Tenses', 'hard', 120, 66),
  t('eng-cond', 'eng', 'eng-gram', 'Conditionals', 'hard', 120, 48),
  t('eng-passive', 'eng', 'eng-gram', 'Passive voice', 'hard', 120, 61),
  t('eng-article', 'eng', 'eng-gram', 'Articles', 'hard', 120, 58),
  t('eng-quant', 'eng', 'eng-gram', 'Quantifiers', 'hard', 120, 54),
  t('eng-noun', 'eng', 'eng-gram', 'Nouns', 'hard', 120, 63),
  t('eng-adj', 'eng', 'eng-gram', 'Adjectives', 'hard', 120, 67),
  t('eng-pron', 'eng', 'eng-gram', 'Pronouns', 'hard', 120, 60),
  t('eng-num', 'eng', 'eng-gram', 'Numerals', 'hard', 120, 57),
  t('eng-adv', 'eng', 'eng-gram', 'Adverbs', 'hard', 120, 55),
  t('eng-word', 'eng', 'eng-vocab', 'Word formation', 'hard', 120, 70),
  t('eng-phrasal', 'eng', 'eng-vocab', 'Phrasal verbs', 'hard', 120, 53),
  t('eng-prep', 'eng', 'eng-vocab', 'Prepositions and Prepositional Phrases', 'hard', 120, 50),
  t('eng-reading', 'eng', 'eng-read', 'Reading', 'hard', 88, 60),
];

export const getSection = (id?: string) => SECTIONS.find((s) => s.id === id);
export const getTopic = (id: string) => CATALOG_TOPICS.find((x) => x.id === id);
/** Mövzu bu sinifdə varmı (grades verilməyibsə — bütün siniflərdə) */
export const topicInGrade = (t: CatalogTopic, grade?: Grade) =>
  grade === undefined || !t.grades || t.grades.includes(grade);
/** Bölmələr bütün siniflər üçün eynidir (grade parametri gələcək üçün saxlanılıb) */
export const sectionsOf = (subjectId: SubjectId, _grade?: Grade) =>
  SECTIONS.filter((s) => s.subjectId === subjectId);
export const topicsOfSubject = (subjectId: SubjectId, grade?: Grade) =>
  CATALOG_TOPICS.filter((t) => t.subjectId === subjectId && topicInGrade(t, grade));
export const topicsOf = (sectionId: string, grade?: Grade) =>
  CATALOG_TOPICS.filter((x) => x.sectionId === sectionId && topicInGrade(x, grade));

export const DIFFICULTY_META: Record<
  Difficulty,
  { label: string; level: 1 | 2 | 3; description: string }
> = {
  easy: { label: 'Asan', level: 1, description: 'Əsas anlayışlar və bir addımlı tapşırıqlar.' },
  medium: { label: 'Orta', level: 2, description: 'Buraxılış imtahanının tipik sualları.' },
  hard: { label: 'Çətin', level: 3, description: 'Çoxaddımlı və yüksək bal üçün tapşırıqlar.' },
};

export const masteryStatus = (mastery: number): 'weak' | 'learning' | 'mastered' =>
  mastery < 60 ? 'weak' : mastery < 80 ? 'learning' : 'mastered';
