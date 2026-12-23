import { EXPANDED_RECORDS, type ExpandedRecord } from '../data/expandedArchive';
import { PAGE_COUNTS } from '../data/pageCounts';
import { attachmentSheets } from '../data/paperMeta';
import { RESEARCH_PAPERS, type ResearchPaper } from '../data/subdivisionsAndPapers';

/*
 * Every document on the site, numbered in date order as one court-ordered release.
 * Records and technical reports share one shape so that one viewer can print both.
 *
 * Text markup: [[6|9]] is a redaction nine characters wide under exemption (b)(6);
 * ==text== was highlighted on the original.
 */

export type CategoryId = 'ashwood' | 'deaths' | 'security' | 'studies' | 'subjects' | 'tether' | 'reports' | 'rooms' | 'facilities' | 'admin' | 'av';

export const CATEGORIES: { id: CategoryId; name: string }[] = [
  { id: 'ashwood', name: 'Ashwood Township (1911)' },
  { id: 'deaths', name: 'Deaths and Serious Incidents' },
  { id: 'security', name: 'Internal Security Investigations' },
  { id: 'subjects', name: 'Research Involving Human Subjects' },
  { id: 'tether', name: 'Program TETHER' },
  { id: 'studies', name: 'Field and Laboratory Studies' },
  { id: 'reports', name: 'Technical Reports' },
  { id: 'facilities', name: 'Buildings and Facilities' },
  { id: 'rooms', name: 'Survey of Unlisted Rooms (1998–2005)' },
  { id: 'admin', name: 'Administrative and Legal' },
  { id: 'av', name: 'Audiovisual Holdings' },
];

const CATEGORY_SLUGS: Record<Exclude<CategoryId, 'reports' | 'admin'>, string> = {
  ashwood: 'ashwood coroner-1911 inquest-shelf-9 ashwood-census-413',
  deaths:
    'lift-3-1987 b4-recovery ward-4b-mortality nurse-statement y2k-terminal-99 corridor-4w-17 retreat-74 katrina-2005 shutdown-2019 covid-ward-2020 lindqvist-leave obituaries',
  security: 'west-wing-1014 copy-room-94 town-hall-13 ward-4b-71 canteen-87 copy-413',
  studies: 'exi-007 exi-014 exi-019 exi-031 prg-09 exi-002 dei-004 entity-h leviathan',
  subjects:
    'eternal exp-77-s exp-82-d exp-91-m exp-95-c ethics-board dms-99-p-results eternal-page-2 eternal-page-3 ward-4b-phase-4 tracer-series-w cohort-n county-jail-contract consent-form-dms-7 h1n1-clinic-2009 series-g-appendix-c lantern-v004',
  tether: 'tether-cover tether-phase-1 tether-phase-2 tether-phase-3 tether-phase-4',
  facilities: 'incidents stairwell-c stairwell-c-radio maintenance-log sign-in-log phone-directory room-14 room-15',
  rooms: 'os-98-u os-98-u-01 os-98-u-04 os-98-u-06 os-98-u-09 os-98-u-11 os-98-u-12 os-98-u-13 os-98-u-19 os-98-u-20 os-98-u-close',
  av: 'vhs-notice',
};
const CATEGORY_OF = new Map(Object.entries(CATEGORY_SLUGS).flatMap(([c, s]) => s.split(' ').map((slug) => [slug, c as CategoryId])));

/** Date a document was written, where the file date is that of a later copy. */
const DOC_DATE: Record<string, string> = {
  ashwood: '1911-10-18', 'coroner-1911': '1911-11-09', obituaries: '1984-01-16', 'b4-recovery': '2008-06-24',
  'sign-in-log': '2009-10-14', 'phone-directory': '2003-10-01', 'copy-room-94': '1994-04-12', 'town-hall-13': '2013-11-04',
  // Files added to after they were written carry the date of the last entry.
  'prg-09': '2024-02-19', 'exi-002': '2024-07-09', 'dms-wp-2011-09': '2024-07-30', 'dms-wp-2014-03': '2025-03-21', 'section-924': '2004-01-30',
  'dms-wp-1984-09': '1992-03-10', 'dms-wp-1989-03': '2011-12-05', 'dms-wp-1980-07': '1986-12-02', 'dms-wp-1972-11': '1973-02-06',
  'dms-wp-2001-04': '2009-12-14', 'dms-wp-2005-08': '2025-03-20', 'dms-wp-2009-10': '2010-03-30', 'room-14': '2026-07-01', 'lift-3-1987': '1994-09-06',
  'exp-77-s': '1977-10-12', 'retreat-74': '1974-12-09', 'ward-4b-71': '1972-02-08', 'canteen-87': '1988-01-19', 'ward-4b-phase-4': '2025-03-14',
  'series-g-appendix-c': '1977-02-22', 'stairwell-c-radio': '1997-09-12', 'copy-413': '2006-09-14', 'exp-82-d': '1983-04-11', 'exp-91-m': '1992-06-14',
};

export type Level = 'TOP SECRET' | 'SECRET' | 'CONFIDENTIAL' | 'RESTRICTED' | 'FOR OFFICIAL USE ONLY' | '';
export type Status = 'Released in full' | 'Released in part' | 'Withheld in full';

export interface Doc {
  no: string;
  slug: string;
  date: string;
  year: number;
  category: CategoryId;
  record: ExpandedRecord;
  title: string;
  pages: number;
  /** Number stamped on the first page. */
  first: number;
  level: Level;
  status: Status;
  exemptions: string[];
}

export const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];

function isoFromLong(s: string): string {
  const m = s.match(/([A-Z][a-z]+) (\d{1,2}), (\d{4})/);
  if (!m) return '1998-01-01';
  return `${m[3]}-${String(MONTHS.indexOf(m[1]) + 1).padStart(2, '0')}-${m[2].padStart(2, '0')}`;
}

export function longDate(iso: string): string {
  const [y, m, d] = iso.split('-').map(Number);
  return `${MONTHS[m - 1]} ${d}, ${y}`;
}

export function shortDate(iso: string): string {
  const [y, m, d] = iso.split('-');
  return `${m}/${d}/${y}`;
}

/** Outside parties keep their first letter; everything after it is redacted. */
const MASKS: [RegExp, string][] = [
  [/thevex\.syndicate@gmail\.com|thevex\.syndicate/g, '[[7E|18]]'],
  [/the Vex Syndicate|Vex Syndicate/g, 'the V[[7E|2]] S[[7E|8]]'],
  [/VEX SYNDICATE|\bVEX\b|\bVex\b/g, 'V[[7E|2]]'],
  [/XxCraftyKingxX/g, 'X[[6|13]]'],
  [/xALEXTHEDESTROYER/g, 'x[[6|16]]'],
  [/XtremeGamer11/g, 'X[[6|12]]'],
  [/AveryTheMayo/g, 'A[[6|11]]'],
  [/D3rLord3/g, 'D[[6|7]]'],
  [/Hummer5718/g, 'H[[6|9]]'],
  [/Derek Hutchins/g, 'D[[6|4]] H[[6|7]]'],
  [/\bHutchins/g, 'H[[6|7]]'],
  [/\bWifies/g, 'W[[6|5]]'],
  [/\bLomedy/g, 'L[[6|5]]'],
  [/\bZachOBuilds/g, 'Z[[6|10]]'],
  [/\bRender\b(?=[),—]| \(host| \/)/g, 'R[[6|5]]'],
  [/\bLuke\b/g, 'L[[6|3]]'],
  [/\bAlex\b/g, 'A[[6|3]]'],
  [/\bAvery\b/g, 'A[[6|4]]'],
  [/"?MCcompanion"?/g, '"M[[7E|10]]"'],
  [/Entity M\b/g, 'DEI-002'],
  [/Entity H\b/g, 'DEI-009'],
  [/Dr\. P\. Anand/g, 'Dr. [[7C|10]]'],
  [/Dr\. H\. Vail/g, 'Dr. [[7C|9]]'],
  [/Technician G\. Iverson/g, 'Technician [[6|12]]'],
  [/Technician Iverson/g, 'Technician [[6|9]]'],
  [/Engineer P\. Lindqvist/g, 'Engineer [[6|13]]'],
];

const mask = (t: string) => MASKS.reduce((s, [re, to]) => s.replace(re, to), t).replace(/the the V/g, 'the V').replace(/DEI-009 \("?DEI-009"?\)|DEI-009 \/ DEI-009/g, 'DEI-009');

function paperToRecord(p: ResearchPaper): ExpandedRecord {
  return {
    slug: p.id,
    aliases: [p.docNumber.toLowerCase()],
    filename: p.docNumber,
    size: '',
    modified: isoFromLong(p.date),
    clearance: p.classification,
    classification: 'TECHNICAL REPORT',
    title: p.title,
    subtitle: `${p.authors.replace(/\.$/, '')}. ${p.division}.`,
    paragraphs: [`ABSTRACT. ${p.abstract}`, ...p.sections.flatMap((s) => [`## ${s.heading}`, ...s.paragraphs])],
    crossLinks: [...p.crossLinks, ...[...(p.relatedPaperIds ?? []), ...(p.continuedIn ? [p.continuedIn] : [])].map((slug) => ({ slug, label: '' }))],
    uncannyNote: p.findingsNote,
  };
}

function applyMasks(rec: ExpandedRecord): ExpandedRecord {
  return {
    ...rec,
    title: mask(rec.title),
    subtitle: mask(rec.subtitle),
    paragraphs: rec.paragraphs.map(mask),
    logs: rec.logs && { label: mask(rec.logs.label), lines: rec.logs.lines.map(mask) },
    uncannyNote: rec.uncannyNote && mask(rec.uncannyNote),
  };
}

function levelOf(rec: ExpandedRecord, year: number): Level {
  if (year < 1940 || /PUBLIC/.test(rec.clearance)) return '';
  if (year < 1953) return 'RESTRICTED';
  const m = `${rec.clearance} ${rec.classification}`.match(/(?:CLASS|LEVEL)\s*(\d)/i);
  const n = m ? Number(m[1]) : 4;
  if (n >= 8) return 'TOP SECRET';
  if (n >= 6) return 'SECRET';
  if (n === 5) return 'CONFIDENTIAL';
  return 'FOR OFFICIAL USE ONLY';
}

/** Records that were public when written, or are printed forms: nothing in them was classified. */
const PLAIN_SLUGS = new Set(['obituaries', 'phone-directory', 'consent-form-dms-7', 'congress-reply-77', 'foia-0412', 'sign-in-log', 'nurse-statement', 'vhs-notice', 'headcount-audit']);

/** Sentences the Department cut from the later files, each under the ground that fits its kind. */
function withCuts(rec: ExpandedRecord, category: CategoryId, year: number): ExpandedRecord {
  if (rec.withheld || year < 1950 || PLAIN_SLUGS.has(rec.slug)) return rec;
  const r = seeded(rec.slug + 'cuts');
  if (r() > 0.78) return rec;
  const level = levelOf(rec, year);
  const code = category === 'admin' ? '5' : category === 'security' || category === 'deaths' ? (r() < 0.6 ? '7C' : '7E') : level === 'SECRET' || level === 'TOP SECRET' ? '1' : '6';
  const open = rec.paragraphs.flatMap((p, i) => (i > 0 && p.length > 140 && !p.startsWith('## ') ? [i] : []));
  if (!open.length) return rec;
  const at = new Set([open[Math.floor(r() * open.length)], ...(open.length > 4 ? [open[Math.floor(r() * open.length)]] : [])]);
  return {
    ...rec,
    paragraphs: rec.paragraphs.map((p, i) => (at.has(i) ? `${p} ${Array.from({ length: 1 + Math.floor(r() * 3) }, () => `[[${code}|${22 + Math.floor(r() * 38)}]]`).join(' ')}` : p)),
  };
}

const allText = (r: ExpandedRecord) => [r.title, r.subtitle, ...r.paragraphs, ...(r.logs ? [r.logs.label, ...r.logs.lines] : []), r.uncannyNote ?? ''].join(' ');

export const EXEMPTION_LABEL: Record<string, string> = {
  '1': '(b)(1)', '3': '(b)(3)', '5': '(b)(5)', '6': '(b)(6)', '7A': '(b)(7)(A)', '7C': '(b)(7)(C)', '7E': '(b)(7)(E)',
  b1: '(b)(1)', b3: '(b)(3)', b5: '(b)(5)', b6: '(b)(6)', b7A: '(b)(7)(A)', b7C: '(b)(7)(C)',
};

export const DOCS: Doc[] = (() => {
  const raw = [
    ...EXPANDED_RECORDS.map((r) => ({ record: applyMasks(r), category: CATEGORY_OF.get(r.slug) ?? ('admin' as CategoryId) })),
    ...RESEARCH_PAPERS.map((p) => ({ record: applyMasks(paperToRecord(p)), category: 'reports' as CategoryId })),
  ].map((d) => ({ ...d, date: DOC_DATE[d.record.slug] ?? d.record.modified.slice(0, 10) }));
  raw.sort((a, b) => a.date.localeCompare(b.date) || a.record.slug.localeCompare(b.record.slug));
  let first = 1;
  return raw.map(({ record: original, category, date }, i) => {
    const year = Number(date.slice(0, 4));
    const record = withCuts(original, category, year);
    const pages = record.withheld?.pages ?? (PAGE_COUNTS[record.slug] ?? 1) + attachmentSheets(record.slug, record.images);
    const used = record.withheld?.exemptions ?? [...allText(record).matchAll(/\[\[(\w+)\|/g)].map((m) => m[1]);
    const exemptions = [...new Set(used.map((e) => EXEMPTION_LABEL[e] ?? e))].sort();
    const doc: Doc = {
      no: `DMS-${String(i + 1).padStart(4, '0')}`,
      slug: record.slug,
      date,
      year,
      category,
      record,
      title: plain(record.title),
      pages,
      first,
      level: levelOf(record, year),
      status: record.withheld ? 'Withheld in full' : exemptions.length ? 'Released in part' : 'Released in full',
      exemptions,
    };
    first += pages;
    return doc;
  });
})();

export const TOTAL_PAGES = DOCS.reduce((n, d) => n + d.pages, 0);

const BY_SLUG = new Map(DOCS.map((d) => [d.slug, d]));
const BY_NO = new Map(DOCS.map((d) => [d.no, d]));
export const docBySlug = (slug: string): Doc | undefined => BY_SLUG.get(slug);
export const docByNo = (no: string): Doc | undefined => BY_NO.get(no);
export const pageStamp = (n: number) => String(n).padStart(6, '0');

export function relatedDocs(rec: ExpandedRecord): Doc[] {
  const slugs = new Set([...rec.crossLinks.map((l) => l.slug), ...(rec.paperLinks ?? []).map((p) => p.paperId)]);
  slugs.delete(rec.slug);
  return [...slugs].flatMap((s) => BY_SLUG.get(s) ?? []).sort((a, b) => a.date.localeCompare(b.date));
}

export function plain(text: string): string {
  return text.replace(/\[\[\w+\|\d+\]\]/g, '█████').replace(/==/g, '');
}

const HAYSTACK = new Map(DOCS.map((d) => [d.slug, `${d.no} ${d.record.withheld ? '' : plain(allText(d.record))} ${d.title} ${d.record.aliases.join(' ')}`.toLowerCase()]));

export function searchDocs(query: string): Doc[] {
  const words = query.toLowerCase().split(/\s+/).filter(Boolean);
  return words.length ? DOCS.filter((d) => words.every((w) => HAYSTACK.get(d.slug)!.includes(w))) : DOCS;
}

/** Small deterministic generator, so each sheet keeps the same marks on every visit. */
export function seeded(seed: string) {
  let h = 2166136261;
  for (let i = 0; i < seed.length; i += 1) h = Math.imul(h ^ seed.charCodeAt(i), 16777619);
  let s = h >>> 0 || 1;
  return () => {
    s ^= s << 13;
    s ^= s >>> 17;
    s ^= s << 5;
    return ((s >>> 0) % 10000) / 10000;
  };
}
