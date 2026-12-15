// Bacarıq testləri (proqramlaşdırma dilləri, məntiq, analitik düşünmə).
// Hər trek: 3 səviyyə (başlanğıc, orta, irəli) × 5 quiz × 20 sual.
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
  | 'analytic';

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
  /** Kodun dili: python, js, java, cpp, cs, sql, html, css */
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

export interface SkillTrack {
  track: SkillTrackId;
  name: string;
  levels: SkillLevel[];
}

const files = import.meta.glob<SkillTrack>('./*.json', { eager: true, import: 'default' });

const ORDER: SkillTrackId[] = ['python', 'js', 'java', 'cpp', 'csharp', 'sql', 'html', 'css', 'logic', 'analytic'];

export const SKILL_TRACKS: SkillTrack[] = Object.values(files).sort(
  (a, b) => ORDER.indexOf(a.track) - ORDER.indexOf(b.track),
);

const byId = new Map(SKILL_TRACKS.map((t) => [t.track, t]));

export const skillTrack = (id: SkillTrackId) => byId.get(id);

/** Səviyyənin quizləri (5 quiz) */
export const skillQuizzes = (id: SkillTrackId, level: SkillLevelId): SkillQuestion[][] =>
  byId.get(id)?.levels.find((l) => l.level === level)?.quizzes ?? [];

const normalize = (s: string) =>
  s.replace(/\s+/g, '').replace(/,/g, '.').replace(/−/g, '-').toLowerCase();

/** Cavabı yoxlayır: qapalı sualda variantın indeksi, açıq sualda yazılmış mətn (boşluq, vergül/nöqtə, böyük/kiçik hərf fərqi nəzərə alınmır) */
export function isSkillAnswerCorrect(q: SkillQuestion, given: number | string | undefined): boolean {
  if (given === undefined || given === '') return false;
  if (q.type === 'open') return normalize(String(given)) === normalize(q.answer ?? '');
  return given === q.correctIndex;
}
