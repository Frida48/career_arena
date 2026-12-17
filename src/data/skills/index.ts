// Bacarıq testləri — iki bölmə: «Proqramlaşdırma dilləri» və «İT bacarıqları» (SKILL_CATEGORIES).
// <trek>.json — 1-ci dəst; ilk 10 trekin <trek>-2.json adlı 2-ci dəsti də var. Dəstlər arasında heç bir sual təkrarlanmır.
// Hər dəstdə hər trek: 3 səviyyə (başlanğıc, orta, irəli) × 5 quiz × 20 sual.
// Başlanğıc və orta: hər quizdə 15 qapalı (5 variant) + 5 açıq sual; irəli: 10 qapalı + 10 açıq.
// JSON faylları tools/skills-gen/ skriptləri ilə yaradılır və yoxlanılır — əl ilə redaktə etməyin.

export type SkillTrackId =
  | 'python'
  | 'js'
  | 'java'
  | 'cpp'
  | 'csharp'
  | 'sql'
  | 'html'
  | 'css'
  | 'logic'
  | 'analytic'
  | 'go'
  | 'rust'
  | 'php'
  | 'ts'
  | 'dsa'
  | 'oop'
  | 'git'
  | 'linux'
  | 'network'
  | 'docker'
  | 'excel'
  | 'devops';

export type SkillLevelId = 'beginner' | 'intermediate' | 'advanced';

export interface SkillQuestion {
  /** Məs.: python-b-q1-01 */
  id: string;
  level: SkillLevelId;
  /** 'single' — 5 variantlı, 'open' — cavab yazılır */
  type: 'single' | 'open';
  text: string;
  /** Kod parçası (monoşrift blokda göstərilməlidir) */
  code?: string;
  /** Kodun dili: python, js, ts, java, cpp, cs, go, rust, php, sql, html, css, bash, dockerfile, yaml, excel */
  lang?: string;
  options?: string[];
  correctIndex?: number;
  answer?: string;
  explanation: string;
}

export interface SkillLevel {
  level: SkillLevelId;
  /** Başlanğıc, Orta, İrəli */
  name: string;
  quizzes: SkillQuestion[][];
}

/** Bölmə: proqramlaşdırma dilləri və ya İT bacarıqları */
export type SkillCategoryId = 'languages' | 'it';

export interface SkillTrack {
  track: SkillTrackId;
  name: string;
  category: SkillCategoryId;
  /** Dəstin nömrəsi (1, 2) */
  set: number;
  levels: SkillLevel[];
}

const files = import.meta.glob<SkillTrack>('./*.json', { eager: true, import: 'default' });

export interface SkillCategory {
  id: SkillCategoryId;
  name: string;
  tracks: SkillTrackId[];
}

/** Bacarıq testlərinin iki bölməsi və onların trekləri (göstərilmə sırası ilə) */
export const SKILL_CATEGORIES: SkillCategory[] = [
  {
    id: 'languages',
    name: 'Proqramlaşdırma dilləri',
    tracks: ['python', 'js', 'ts', 'java', 'cpp', 'csharp', 'go', 'rust', 'php', 'sql', 'html', 'css'],
  },
  {
    id: 'it',
    name: 'İT bacarıqları',
    tracks: ['dsa', 'oop', 'git', 'linux', 'network', 'docker', 'devops', 'excel', 'logic', 'analytic'],
  },
];

const ORDER: SkillTrackId[] = SKILL_CATEGORIES.flatMap((c) => c.tracks);

/** Bütün dəstlər: əvvəl trek sırası, sonra dəst nömrəsi */
export const SKILL_TRACKS: SkillTrack[] = Object.values(files)
  .map((t) => ({ ...t, set: t.set ?? 1 }))
  .sort((a, b) => ORDER.indexOf(a.track) - ORDER.indexOf(b.track) || a.set - b.set);

const key = (id: SkillTrackId, set: number) => `${id}#${set}`;
const byId = new Map(SKILL_TRACKS.map((t) => [key(t.track, t.set), t]));

export const skillTrack = (id: SkillTrackId, set = 1) => byId.get(key(id, set));

/** Bölmənin trekləri (hər trekin 1-ci dəsti) */
export const skillTracksByCategory = (id: SkillCategoryId) =>
  SKILL_TRACKS.filter((t) => t.category === id && t.set === 1);

/** Trekin mövcud dəstləri */
export const skillSets = (id: SkillTrackId) => SKILL_TRACKS.filter((t) => t.track === id).map((t) => t.set);

/** Səviyyənin quizləri (5 quiz) */
export const skillQuizzes = (id: SkillTrackId, level: SkillLevelId, set = 1): SkillQuestion[][] =>
  byId.get(key(id, set))?.levels.find((l) => l.level === level)?.quizzes ?? [];

const normalize = (s: string) =>
  s.replace(/\s+/g, '').replace(/,/g, '.').replace(/−/g, '-').toLowerCase();

/** Cavabı yoxlayır: qapalı sualda variantın indeksi, açıq sualda yazılmış mətn (boşluq, vergül/nöqtə, böyük/kiçik hərf fərqi nəzərə alınmır) */
export function isSkillAnswerCorrect(q: SkillQuestion, given: number | string | undefined): boolean {
  if (given === undefined || given === '') return false;
  if (q.type === 'open') return normalize(String(given)) === normalize(q.answer ?? '');
  return given === q.correctIndex;
}
