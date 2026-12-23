import { Fragment, useEffect, useLayoutEffect, useMemo, useRef, useState, type CSSProperties, type ReactNode } from 'react';
import MARGINALIA from '../data/marginalia.json';
import MARK_SIZES from '../data/markSizes.json';
import { paperMeta, type Exhibit, type PaperMeta } from '../data/paperMeta';
import { EXEMPTION_LABEL, longDate, pageStamp, seeded, shortDate, type Doc } from '../lib/records';

/*
 * Prints a document on A4 sheets. The text is laid out once off screen, then cut
 * into pages at sentence boundaries, so every sheet is a real page.
 */
const PAGE_W = 794;
const TEXT_W = 596;
const TEXT_H = 890;
const RELEASED = '11/20/2026';
const CASE_NO = '1:22-cv-09913';

const MARKS = 'assets/paper/marks/';
const NOTES: Record<string, { text: string; ink: string }> = MARGINALIA;
const SIZES: Record<string, number[]> = MARK_SIZES;

/** The wear laid over type and stamps. Type is invisible until its mask arrives, so no sheet is shown before then. */
const WEAR: Record<string, string> = { old: 'ribbon', typed: 'ribbon', laser: 'toner', modern: 'print' };
const fetched = new Map<string, Promise<unknown>>();

function fetchPicture(src: string): Promise<unknown> {
  let p = fetched.get(src);
  if (!p) {
    const img = new Image();
    img.fetchPriority = 'high';
    img.crossOrigin = 'anonymous'; // as the browser asks for masks, so that they are not sent for twice
    img.src = src;
    p = img.decode().catch(() => fetched.delete(src));
    fetched.set(src, p);
  }
  return p;
}

/** Sent for while the notice is being read. */
export function fetchPaper() {
  for (const w of ['toner', 'print', 'ribbon', 'rubber']) void fetchPicture(`${MARKS}${w}.webp`);
}

const MOST_WAIT = 15000;

/** One sheet. A scan is a single picture, so paper, type and stamps all appear together or not at all. */
function Leaf({ kind, label, children }: { kind: string; label: string; children: ReactNode }) {
  const el = useRef<HTMLElement>(null);
  const [waiting, setWaiting] = useState(true);

  useEffect(() => {
    let live = true;
    const pictures = [...(el.current?.querySelectorAll('img') ?? [])].map((i) => i.decode().catch(() => 0));
    const has = (q: string) => el.current?.querySelector(q);
    const wear = [WEAR[kind], has('.fax-line, .mount-head') && 'toner', has('.rubber') && 'rubber'].filter(Boolean).map((w) => fetchPicture(`${MARKS}${w}.webp`));
    const all = Promise.all([...pictures, ...wear, has('.master-note') && fetchPicture('assets/paper/slip.webp')]);
    void Promise.race([all, new Promise((r) => setTimeout(r, MOST_WAIT))]).then(() => {
      // The sheet is drawn under its cover; give the browser time to finish before lifting it.
      setTimeout(() => live && setWaiting(false), 60);
    });
    return () => {
      live = false;
    };
  }, [kind]);

  return (
    <section ref={el} className={`sheet era-${kind}`} aria-label={label}>
      {children}
      {waiting && <div className="sheet-wait"><span>{label}</span></div>}
    </section>
  );
}

/** Something put on the page by hand or by rubber stamp. The artwork is twice the printed size. */
function Mark({ name, alt = '', className, scale = 1, style }: { name: string; alt?: string; className?: string; scale?: number; style?: CSSProperties }) {
  const [w, h] = SIZES[name] ?? [0, 0];
  if (!w) return null;
  return <img src={`${MARKS}${name}.webp`} alt={alt} className={className} width={Math.round((w / 2) * scale)} height={Math.round((h / 2) * scale)} style={style} />;
}

/** A remark in the margin beside a paragraph. */
function MarginNote({ id }: { id: string }) {
  const note = NOTES[id];
  if (!note) return null;
  const w = (SIZES[`note-${id}`]?.[0] ?? 0) / 2;
  const bracket = note.ink === 'red' ? 'red' : note.ink === 'pencil' ? 'pencil' : null;
  return (
    <span className="margin-note">
      {bracket && <img src={`${MARKS}mark-bracket-${bracket}.webp`} alt="" className="bracket" />}
      <Mark name={`note-${id}`} alt={`Handwritten: ${note.text.replace('\n', ' ')}`} scale={Math.min(1, 74 / w)} />
    </span>
  );
}

/* ---------- text ---------- */

function Redacted({ code, width }: { code: string; width: number }) {
  return (
    <span className="redacted" title={`Redacted under FOIA exemption ${EXEMPTION_LABEL[code] ?? code}`}>
      <span className="redacted-bar" aria-hidden="true" style={{ width: `${width}ch` }} />
      <span className="redacted-code">{(EXEMPTION_LABEL[code] ?? code).replace(/\((\w)\)/g, '$1')}</span>
      <span className="sr-only">[redacted]</span>
    </span>
  );
}

export function Rich({ text }: { text: string }) {
  let marked = false;
  return (
    <>
      {text.split(/(\[\[\w+\|\d+\]\]|==)/).map((part, i) => {
        if (part === '==') {
          marked = !marked;
          return null;
        }
        const m = part.match(/^\[\[(\w+)\|(\d+)\]\]$/);
        const node = m ? <Redacted code={m[1]} width={Number(m[2])} /> : part;
        return marked ? <mark key={i}>{node}</mark> : <Fragment key={i}>{node}</Fragment>;
      })}
    </>
  );
}

/** Splits a paragraph into sentences, never inside a highlighted passage. */
function sentences(text: string): string[] {
  const out: string[] = [];
  for (const piece of text.split(/(?<=[.?!][”"’)]?(?:==)?)\s+(?=[A-Z0-9"“‘([=])/)) {
    const last = out[out.length - 1];
    if (last !== undefined && (last.split('==').length % 2 === 0 || /(?:\b(?:Dr|Mr|Mrs|Ms|No|Nos|St|vs|Rev|approx|Sgt|Adm|Maj)|\b[A-Z])\.$/.test(last))) out[out.length - 1] = `${last} ${piece}`;
    else out.push(piece);
  }
  return out;
}

/* ---------- blocks ---------- */

type Block =
  | { t: 'node'; key: string; node: ReactNode; keep?: boolean }
  | { t: 'para'; key: string; parts: string[]; note: string }
  | { t: 'sheet'; key: string; node?: ReactNode; plate?: Exhibit };

/** One sheet: what is on it, how much of it is filled, and a scan that covers all of it, if any. */
interface Page {
  nodes: ReactNode[];
  used: number;
  plate?: Exhibit;
}

function Paragraph({ parts, cont, note }: { parts: string[]; cont?: boolean; note: string }) {
  const first = parts[0] ?? '';
  const m = !cont ? first.match(/^([A-Z0-9][A-Z0-9 ,.()’'&/:;-]{2,90}?)(\.|:| —)(?=\s|$)/) : null;
  return (
    <div className="para">
      {!cont && <MarginNote id={note} />}
    <p className="paper-p">
      {parts.map((s, i) => (
        <span key={i} data-s="">
          {i === 0 && m ? (
            <>
              <span className="lead-in">{m[1] + m[2]}</span>
              <Rich text={first.slice(m[0].length)} />
            </>
          ) : (
            <Rich text={s} />
          )}{' '}
        </span>
      ))}
    </p>
    </div>
  );
}

function Head({ doc, meta }: { doc: Doc; meta: PaperMeta }) {
  const { record, year } = doc;
  const title = <Rich text={record.title} />;
  if (meta.kind === 'form') {
    return (
      <header className="form-head">
        <div className="form-top">
          <span>
            {meta.form} {year < 1986 ? '(6-66)' : year < 2001 ? '(REV. 3-86)' : '(REV. 10-01)'}
          </span>
          <span>{year < 1986 ? 'BUDGET BUREAU NO. NOT REQUIRED' : 'PREVIOUS EDITIONS ARE OBSOLETE'}</span>
        </div>
        <div className="form-title">
          <b>{meta.formTitle}</b>
          {meta.office && <span>{meta.office}</span>}
        </div>
        <div className="form-grid">
          {(meta.boxes ?? []).map(([k, v], i) => (
            <div key={k}>
              <small>
                {i + 1}. {k.toUpperCase()}
              </small>
              <span>
                <Rich text={v} />
              </span>
            </div>
          ))}
        </div>
        <div className="form-subject">
          <small>{(meta.boxes?.length ?? 0) + 1}. SUBJECT</small>
          <h1>{title}</h1>
          <p>
            <Rich text={record.subtitle} />
          </p>
        </div>
        <small className="form-narr">{(meta.boxes?.length ?? 0) + 2}. NARRATIVE (Continue on plain sheets if necessary)</small>
      </header>
    );
  }
  if (meta.kind === 'plain') {
    return (
      <header className="plain-head">
        {meta.office?.split('\n').map((l) => <div key={l}>{l}</div>)}
        <h1>{title}</h1>
        <p>
          <Rich text={record.subtitle} />
        </p>
      </header>
    );
  }
  const letterhead = (
    <div className="letterhead">
      <img src="assets/exhibits/seal.png" alt="" />
      <div>
        <b>DEPARTMENT OF METAPHYSICAL SCIENCES</b>
        <span>{meta.office ?? 'Office of the Director'}</span>
        <span>{year < 1964 ? 'Washington 25, D.C.' : 'Washington, D.C.'}</span>
      </div>
    </div>
  );
  if (meta.kind === 'memo')
    return (
      <header>
        {letterhead}
        <div className="memo-word">{year < 1995 ? 'OFFICE MEMORANDUM' : 'MEMORANDUM'}</div>
        <dl className="memo-lines">
          <dt>DATE:</dt>
          <dd>{longDate(doc.date)}</dd>
          <dt>TO:</dt>
          <dd>{meta.to ?? 'Director'}</dd>
          <dt>FROM:</dt>
          <dd>{meta.from ?? meta.office ?? 'Records Officer'}</dd>
          <dt>SUBJECT:</dt>
          <dd>
            <h1>{title}</h1>
          </dd>
        </dl>
        <p className="memo-sub">
          <Rich text={record.subtitle} />
        </p>
      </header>
    );
  if (meta.kind === 'letter')
    return (
      <header>
        {letterhead}
        <p className="letter-date">{longDate(doc.date)}</p>
        <p className="letter-to">
          {meta.to?.split('\n').map((l, i) => (
            <span key={i}>
              <Rich text={l} />
            </span>
          ))}
        </p>
        <h1 className="sr-only">{title}</h1>
      </header>
    );
  return (
    <header className="report-head">
      {letterhead}
      <h1>{title}</h1>
      <p>
        <Rich text={record.subtitle} />
      </p>
      <p>{meta.kind === 'minutes' ? `MINUTES — ${longDate(doc.date)}` : longDate(doc.date)}</p>
    </header>
  );
}

function Signature({ name, title }: { name: string; title: string }) {
  const file = `sign-${name.split(',')[0].toLowerCase().replace(/\./g, '').replace(/ /g, '-')}`;
  return (
    <div className="signature">
      <Mark name={file} alt="Signature" />
      <span>{name}</span>
      <span>{title}</span>
    </div>
  );
}

function blocksOf(doc: Doc, meta: PaperMeta): Block[] {
  const { record } = doc;
  const out: Block[] = [{ t: 'node', key: 'head', node: <Head doc={doc} meta={meta} /> }];
  record.paragraphs.forEach((p, i) => {
    if (p.startsWith('## ')) out.push({ t: 'node', key: `h${i}`, keep: true, node: <h2 className="paper-h2"><Rich text={p.slice(3)} /></h2> });
    else out.push({ t: 'para', key: `p${i}`, parts: sentences(p), note: `${doc.slug}-${i}` });
  });
  if (record.logs) {
    out.push({ t: 'node', key: 'log-label', keep: true, node: <h2 className="log-label"><Rich text={record.logs.label} /></h2> });
    record.logs.lines.forEach((l, i) =>
      out.push({ t: 'node', key: `l${i}`, node: <div className={`log-line${i === record.logs!.lines.length - 1 ? ' last' : ''}`}><Rich text={l || ' '} /></div> }),
    );
  }
  if (meta.sign) out.push({ t: 'node', key: 'sign', node: <Signature {...meta.sign} /> });
  meta.plates?.forEach((p) => out.push({ t: 'sheet', key: p.src, plate: p }));
  const shots = [...(meta.exhibits ?? []), ...(record.images ?? [])];
  // Photographs go two to a sheet, as they were mounted; scanned pages get a sheet each.
  const scans = shots.filter((s) => s.src.endsWith('.png') && doc.slug === 'eternal');
  const photos = shots.filter((s) => !scans.includes(s));
  // The first is a full page; the rest are part pages and share a sheet.
  [scans.slice(0, 1), scans.slice(1)].forEach((group, i) => {
    if (group.length)
      out.push({
        t: 'sheet',
        key: `scan${i}`,
        node: group.map((s) => (
          <figure key={s.src} className="scan">
            <img src={s.src} alt={s.alt} />
            <figcaption>{s.caption}</figcaption>
          </figure>
        )),
      });
  });
  for (let i = 0; i < photos.length; i += 2)
    out.push({
      t: 'sheet',
      key: `photo${i}`,
      node: (
        <div className="mount">
          <div className="mount-head">PHOTOGRAPHS — {doc.record.classification.split('·').slice(0, 2).join('·')}</div>
          {photos.slice(i, i + 2).map((s, j) => (
            <figure key={s.src} className="print" style={{ transform: `rotate(${(seeded(s.caption)() - 0.5) * 1.8}deg)` }}>
              <img src={s.src} alt={s.alt} fetchPriority="low" />
              <figcaption>
                {i + j + 1}. {s.caption}
              </figcaption>
            </figure>
          ))}
        </div>
      ),
    });
  if (record.uncannyNote)
    out.push({
      t: 'node',
      key: 'note',
      node: (
        <aside className="master-note" style={{ rotate: `${((seeded(doc.slug + 'slip')() - 0.5) * 1.7).toFixed(2)}deg` }}>
          <img
            className="slip-staple"
            src="assets/paper/marks/staple.webp"
            alt=""
            style={{ rotate: `${(-55 + seeded(doc.slug + 'staple')() * 32).toFixed(1)}deg`, translate: `${(seeded(doc.slug + 'sx')() * 5 - 1).toFixed(1)}px ${(seeded(doc.slug + 'sy')() * 12 - 5).toFixed(1)}px` }}
          />
          <b>SPECIAL MASTER’S NOTE</b>
          <span className="slip-ref">Attached to {doc.no} at review, November 2026</span>
          <p>
            <Rich text={record.uncannyNote} />
          </p>
        </aside>
      ),
    });
  return out;
}

const LOOSE = (b: Block) => (b.t === 'para' ? <Paragraph parts={b.parts} note={b.note} /> : b.node);

/* ---------- page breaking ---------- */

function paginate(blocks: Block[], host: HTMLElement): Page[] {
  const pages: Page[] = [{ nodes: [], used: 0 }];
  let used = 0;
  const open = () => {
    pages.push({ nodes: [], used: 0 });
    used = 0;
  };
  const put = (n: ReactNode, h: number) => {
    const page = pages[pages.length - 1];
    page.nodes.push(n);
    used += h;
    page.used = used;
  };
  // The reviewer's note is stuck to the last page of text, before any photographs.
  const order = [...blocks.filter((b) => b.t !== 'sheet'), ...blocks.filter((b) => b.t === 'sheet')];
  for (const b of order) {
    if (b.t === 'sheet') {
      if (used) open();
      pages[pages.length - 1].plate = b.plate;
      put(<Fragment key={b.key}>{b.node}</Fragment>, TEXT_H);
      continue;
    }
    const el = host.querySelector<HTMLElement>(`[data-b="${b.key}"]`)!;
    const h = el.getBoundingClientRect().height;
    if (b.t === 'node') {
      if (used && used + h + (b.keep ? 60 : 0) > TEXT_H) open();
      put(<Fragment key={b.key}>{b.node}</Fragment>, h);
      continue;
    }
    if (used + h <= TEXT_H) {
      put(<Paragraph key={b.key} parts={b.parts} note={b.note} />, h);
      continue;
    }
    // Carry over whole sentences.
    const top = el.getBoundingClientRect().top;
    const ends = [...el.querySelectorAll('[data-s]')].map((s) => {
      const r = s.getClientRects();
      return r[r.length - 1].bottom - top;
    });
    let k = 0;
    while (k < ends.length && used + ends[k] <= TEXT_H) k += 1;
    if (k > 0 && ends[k - 1] > 34) put(<Paragraph key={`${b.key}a`} parts={b.parts.slice(0, k)} note={b.note} />, ends[k - 1]);
    else k = 0;
    open();
    put(<Paragraph key={`${b.key}b`} parts={b.parts.slice(k)} note={b.note} cont={k > 0} />, h - (k ? ends[k - 1] : 0) + (k ? 21 : 0));
  }
  return pages;
}

/* ---------- the sheet ---------- */

const era = (year: number) => (year < 1940 ? 'old' : year < 1986 ? 'typed' : year < 2001 ? 'laser' : 'modern');

/** An irregular stain, as a photocopier would record it. */
function Stain({ seed, note }: { seed: string; note: string }) {
  const r = seeded(seed + 'stain');
  const id = `st-${seed}`;
  return (
    <div className="stain">
      <svg viewBox="0 0 300 260" aria-hidden="true">
        <filter id={id} x="-20%" y="-20%" width="140%" height="140%">
          <feTurbulence type="fractalNoise" baseFrequency="0.021" numOctaves="4" seed={Math.floor(r() * 90)} result="n" />
          <feDisplacementMap in="SourceGraphic" in2="n" scale="62" result="d" />
          <feGaussianBlur in="d" stdDeviation="0.7" result="s" />
          <feTurbulence type="fractalNoise" baseFrequency="0.05 0.035" numOctaves="4" seed="7" result="m" />
          <feColorMatrix in="m" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 2.6 -0.45" result="mask" />
          <feComposite in="s" in2="mask" operator="in" />
        </filter>
        <defs>
          {/* Dried from the edge inward, so the rim is darkest. */}
          <radialGradient id={`${id}g`}>
            <stop offset="0" stopColor="#4a221a" stopOpacity="0.5" />
            <stop offset="0.72" stopColor="#47201a" stopOpacity="0.56" />
            <stop offset="0.93" stopColor="#2c100d" stopOpacity="0.86" />
            <stop offset="1" stopColor="#2c100d" stopOpacity="0.5" />
          </radialGradient>
        </defs>
        <g filter={`url(#${id})`}>
          <ellipse cx="185" cy="120" rx="82" ry="58" fill={`url(#${id}g)`} />
          <circle cx="78" cy="196" r="11" fill="#2a1512" fillOpacity="0.55" />
          <circle cx="52" cy="222" r="5" fill="#2a1512" fillOpacity="0.55" />
          <circle cx="104" cy="60" r="6" fill="#2a1512" fillOpacity="0.5" />
        </g>
      </svg>
      <span>[{note}]</span>
    </div>
  );
}

/** Blank sheets by period. Punched files and stapled files are kept apart; the first of each is a cover page. */
const STOCK: Record<string, string[][]> = {
  old: [['old-1', 'old-2', 'old-3'], ['old-3', 'old-2', 'old-1']],
  typed: [['typed-1', 'typed-2', 'typed-4', 'typed-7'], ['typed-3', 'typed-5', 'typed-6']],
  laser: [['laser-1', 'laser-3', 'laser-5'], ['laser-2', 'laser-4', 'laser-6']],
  modern: [['modern-2', 'modern-4'], ['modern-1', 'modern-3', 'modern-5']],
};

function stockFor(doc: Doc, n: number) {
  const kinds = STOCK[era(doc.year)];
  const set = kinds[Math.floor(seeded(`${doc.slug}stock`)() * kinds.length)];
  // The cover sheet carries the paper clip, so it is used once.
  return `assets/paper/${n === 1 || set.length < 3 ? set[(n - 1) % set.length] : set[1 + (n % (set.length - 1))]}.webp`;
}

const later = (iso: string, days: number) => new Date(Date.parse(`${iso}T12:00:00Z`) + days * 864e5).toISOString().slice(0, 10);

/** What the file room put on the empty part of a last page. */
function Filing({ doc, top, space }: { doc: Doc; top: number; space: number }) {
  const r = seeded(`${doc.slug}filing`);
  const [, m, d] = later(doc.date, 2 + Math.floor(r() * 9)).split('-');
  const y = later(doc.date, 2).slice(0, 4);
  const month = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'][Number(m) - 1];
  const office = doc.slug === 'ashwood' ? 'U.S. GEOLOGICAL SURVEY' : doc.year < 1940 ? 'CLERK, HOLLIS COUNTY' : 'DMS CENTRAL RECORDS';
  const second = ['FILE COPY', 'PERMANENT\nDO NOT DESTROY', 'NO REPLY\nREQUIRED', ''][Math.floor(r() * 4)];
  // No two impressions are inked alike: each takes a different piece of the wear, turned a different way.
  const worn = (): CSSProperties => ({ maskImage: `url(${MARKS}rubber.webp)`, maskSize: '600px 600px', maskPosition: `${-Math.floor(r() * 600)}px ${-Math.floor(r() * 600)}px` });
  return (
    <>
      <div className={`rubber dater ink-${['violet', 'blue', 'red'][Math.floor(r() * 3)]}`} style={{ ...worn(), left: 20 + r() * 250, top: top + 60 + r() * Math.min(260, space - 190), rotate: `${(r() - 0.5) * 9}deg` }}>
        <b>{doc.year < 1940 ? 'FILED' : 'RECEIVED'}</b>
        <span className="rubber-date">
          {month} {Number(d)} {y}
        </span>
        <span>{office}</span>
      </div>
      {second && space > 380 && doc.year > 1940 && (
        <div className="rubber box ink-red" style={{ ...worn(), left: 360 + r() * 60, top: top + 210 + r() * (space - 340), rotate: `${(r() - 0.5) * 12}deg` }}>
          {second.split('\n').map((l) => (
            <b key={l}>{l}</b>
          ))}
        </div>
      )}
    </>
  );
}

function Sheet({ doc, meta, n, of, page, last }: { doc: Doc; meta: PaperMeta; n: number; of: number; page: Page; last: boolean }) {
  const r = seeded(`${doc.slug}-${n}`);
  const tilt = (r() - 0.5) * (doc.year < 1986 ? 0.7 : 0.4);
  const downgraded = doc.level && doc.level !== 'FOR OFFICIAL USE ONLY';
  const level = `level-${doc.level.toLowerCase().replace(' ', '-')}`;
  const press = () => (doc.year >= 2001 ? 'p' : Math.floor(r() * 6));
  const mark = (at: string) =>
    doc.level && (
      <div className={at} style={downgraded ? { translate: `${(r() - 0.5) * 70}px ${(r() - 0.5) * 8}px` } : undefined}>
        {downgraded ? <Mark name={`${level}-${press()}`} alt={`${doc.level}, struck out`} /> : <span className="plain-mark">{doc.level}</span>}
      </div>
    );
  const spare = TEXT_H - page.used;
  return (
    <Leaf kind={era(doc.year)} label={`Page ${n} of ${of}`}>
      <img className="sheet-scan" src={page.plate?.src ?? stockFor(doc, n)} alt={page.plate?.alt ?? ''} />
      {mark('mark-top')}
      {n === 1 && <Mark name={`note-top-${doc.slug}`} alt={`Handwritten: ${NOTES[`top-${doc.slug}`]?.text.replace('\n', ' ') ?? ''}`} className={NOTES[`top-${doc.slug}`]?.text.includes('\n') ? 'top-note two-lines' : 'top-note'} />}
      {!page.plate && (
        <>
          {n > 1 && doc.year >= 1986 && doc.year < 2001 && r() < 0.5 && (
            <div className="fax-line">
              {shortDate(doc.date)} 16:{10 + n} &nbsp; DMS RECORDS &nbsp; 202 555 0142 &nbsp; P.{String(n).padStart(2, '0')}
            </div>
          )}
          <div className="sheet-text" style={{ rotate: `${tilt.toFixed(2)}deg` }}>
            {page.nodes}
            {last && spare > 250 && <Filing doc={doc} top={page.used} space={spare} />}
          </div>
          {meta.stain && n === 2 && <Stain seed={doc.slug} note={meta.stain} />}
          <div className="sheet-no">{of > 1 ? `– ${n} –` : ''}</div>
        </>
      )}
      {mark('mark-bottom')}
      {n === 1 && downgraded && <Mark name={`declassified-${Math.floor(r() * 3)}`} alt={`Stamp: Declassified. Authority: order of court, ${CASE_NO}. ${RELEASED}`} className="declass" />}
      <div className="release-line">
        <span>Case {CASE_NO}  Released {RELEASED}</span>
        <span className="page-stamp">DMS-{pageStamp(doc.first + n - 1)}</span>
      </div>
    </Leaf>
  );
}

function WithheldSheet({ doc }: { doc: Doc }) {
  const w = doc.record.withheld!;
  const all = ['(b)(1)', '(b)(3)', '(b)(5)', '(b)(6)', '(b)(7)(A)', '(b)(7)(C)'];
  return (
    <Leaf kind="modern" label="Withdrawal sheet">
      <img className="sheet-scan" src="assets/paper/modern-3.webp" alt="" />
      <div>
        <div className="sheet-text withdrawal">
          <h1>WITHDRAWAL SHEET</h1>
          <p>
            <b>{w.pages}</b> page{w.pages === 1 ? '' : 's'} withheld entirely at this location in the file.
          </p>
          <table>
            <tbody>
              <tr><th>Document</th><td>{doc.no}</td></tr>
              <tr><th>Description</th><td><Rich text={doc.record.title} /></td></tr>
              <tr><th>Date</th><td>{longDate(doc.date)}</td></tr>
              <tr><th>Page numbers reserved</th><td>DMS-{pageStamp(doc.first)}{w.pages > 1 ? ` to DMS-${pageStamp(doc.first + w.pages - 1)}` : ''}</td></tr>
              <tr><th>Reason</th><td>{w.reason}</td></tr>
            </tbody>
          </table>
          <p>Exemptions claimed:</p>
          <ul>
            {all.map((e) => (
              <li key={e}>
                <span className="tick">{doc.exemptions.includes(e) ? 'X' : ''}</span> 5 U.S.C. 552{e}
              </li>
            ))}
          </ul>
          <p>This sheet stands in place of the document. No part of the document could reasonably be released.</p>
        </div>
      </div>
      <div className="release-line">
        <span>Case {CASE_NO}  Released {RELEASED}</span>
        <span className="page-stamp">DMS-{pageStamp(doc.first)}</span>
      </div>
    </Leaf>
  );
}

export default function Paper({ doc }: { doc: Doc }) {
  const meta = useMemo(() => paperMeta(doc), [doc]);
  const blocks = useMemo(() => (doc.record.withheld ? [] : blocksOf(doc, meta)), [doc, meta]);
  const host = useRef<HTMLDivElement>(null);
  const frame = useRef<HTMLDivElement>(null);
  const [pages, setPages] = useState<Page[] | null>(null);
  const [zoom, setZoom] = useState(1);

  useLayoutEffect(() => {
    if (host.current) setPages(paginate(blocks, host.current));
  }, [blocks]);

  useLayoutEffect(() => {
    const el = frame.current;
    if (!el) return;
    const fit = () => setZoom(Math.min(1, el.clientWidth / PAGE_W));
    fit();
    const ro = new ResizeObserver(fit);
    ro.observe(el);
    return () => ro.disconnect();
  }, []);

  const textPages = (pages?.length ?? 0) - blocks.filter((b) => b.t === 'sheet').length;

  return (
    <div ref={frame} className="paper-frame">
      {!doc.record.withheld && (
        <div className="measure" aria-hidden="true">
          <div ref={host} className={`sheet-text era-${era(doc.year)}`} style={{ width: TEXT_W, height: 'auto' }}>
            {blocks.map((b) =>
              b.t === 'sheet' ? null : (
                <div key={b.key} data-b={b.key} className="flow">
                  {LOOSE(b)}
                </div>
              ),
            )}
          </div>
        </div>
      )}
      <div className="sheets" style={{ zoom }} data-pages={doc.record.withheld ? undefined : textPages} data-slug={doc.slug}>
        {doc.record.withheld ? (
          <WithheldSheet doc={doc} />
        ) : (
          pages?.map((p, i) => (
            <Sheet key={i} doc={doc} meta={meta} n={i + 1} of={pages.length} page={p} last={i === textPages - 1} />
          ))
        )}
      </div>
    </div>
  );
}
