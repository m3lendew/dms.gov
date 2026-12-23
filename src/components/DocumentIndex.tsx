import { useMemo } from 'react';
import { CATEGORIES, DOCS, searchDocs, shortDate, type CategoryId, type Doc, type Status } from '../lib/records';

const STATUSES: Status[] = ['Released in full', 'Released in part', 'Withheld in full'];
const DECADES = [...new Set(DOCS.map((d) => Math.floor(d.year / 10) * 10))].sort();

function Rows({ docs }: { docs: Doc[] }) {
  return (
    <table className="grid index">
      <thead>
        <tr>
          <th scope="col">Document</th>
          <th scope="col">Date</th>
          <th scope="col">Title</th>
          <th scope="col">Pages</th>
          <th scope="col">Status</th>
        </tr>
      </thead>
      <tbody>
        {docs.map((d) => (
          <tr key={d.no}>
            <td className="nowrap">{d.no}</td>
            <td className="nowrap">{shortDate(d.date)}</td>
            <td>
              <a href={`#/doc/${d.no}`}>{d.title}</a>
            </td>
            <td className="num">{d.pages}</td>
            <td>{d.status.replace('Released in ', 'In ').replace('Withheld in full', 'Withheld')}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

/** The whole release on one page, grouped so that any file can be reached by browsing. */
export default function DocumentIndex({ query }: { query: URLSearchParams }) {
  const q = query.get('q') ?? '';
  const cat = query.get('cat') ?? '';
  const decade = query.get('decade') ?? '';
  const status = query.get('status') ?? '';
  const by = query.get('by') === 'date' ? 'date' : 'subject';

  const set = (key: string, value: string) => {
    const next = new URLSearchParams(query);
    if (value) next.set(key, value);
    else next.delete(key);
    const s = next.toString();
    window.location.hash = `#/index${s ? `?${s}` : ''}`;
  };

  const docs = useMemo(
    () =>
      searchDocs(q).filter(
        (d) => (!cat || d.category === cat) && (!decade || Math.floor(d.year / 10) * 10 === Number(decade)) && (!status || d.status === status),
      ),
    [q, cat, decade, status],
  );

  const groups: [string, string, Doc[]][] =
    by === 'date'
      ? DECADES.map((y) => [String(y), `${y} to ${y + 9}`, docs.filter((d) => Math.floor(d.year / 10) * 10 === y)])
      : CATEGORIES.map((c) => [c.id as CategoryId, c.name, docs.filter((d) => d.category === c.id)]);
  const shown = groups.filter((g) => g[2].length);

  return (
    <>
      <h1>Document Index</h1>
      <p>
        Every document in the release is listed here. Documents are numbered in order of date. Titles are those on the originals.
      </p>
      <form className="filters" key={query.toString()} onSubmit={(e) => { e.preventDefault(); set('q', String(new FormData(e.currentTarget).get('q') ?? '').trim()); }}>
        <label>
          Words in document
          <input name="q" defaultValue={q} />
        </label>
        <label>
          Subject
          <select value={cat} onChange={(e) => set('cat', e.target.value)}>
            <option value="">All subjects</option>
            {CATEGORIES.map((c) => (
              <option key={c.id} value={c.id}>
                {c.name}
              </option>
            ))}
          </select>
        </label>
        <label>
          Date
          <select value={decade} onChange={(e) => set('decade', e.target.value)}>
            <option value="">All dates</option>
            {DECADES.map((y) => (
              <option key={y} value={y}>
                {y} to {y + 9}
              </option>
            ))}
          </select>
        </label>
        <label>
          Status
          <select value={status} onChange={(e) => set('status', e.target.value)}>
            <option value="">Any status</option>
            {STATUSES.map((s) => (
              <option key={s}>{s}</option>
            ))}
          </select>
        </label>
        <label>
          List by
          <select value={by} onChange={(e) => set('by', e.target.value === 'date' ? 'date' : '')}>
            <option value="subject">Subject</option>
            <option value="date">Date</option>
          </select>
        </label>
        <button type="submit">Search</button>
      </form>
      <p aria-live="polite">
        {docs.length} of {DOCS.length} documents.{' '}
        {(q || cat || decade || status) && <a href="#/index">Show all documents</a>}
      </p>
      {shown.length > 1 && (
        <ul className="jump">
          {shown.map(([id, name, list]) => (
            <li key={id}>
              <button type="button" onClick={() => document.getElementById(`g-${id}`)?.scrollIntoView()}>
                {name}
              </button>{' '}
              ({list.length})
            </li>
          ))}
        </ul>
      )}
      {shown.map(([id, name, list]) => (
        <section key={id} id={`g-${id}`}>
          <h2>{name}</h2>
          <Rows docs={list} />
        </section>
      ))}
      {!docs.length && <p>No documents match. Withheld documents can be found only by title and number.</p>}
    </>
  );
}
