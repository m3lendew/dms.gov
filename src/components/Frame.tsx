import { useState, type ReactNode } from 'react';
import { CATEGORIES } from '../lib/records';

const NAV: [string, string][] = [
  ['', 'Reading Room'],
  ['index', 'Document Index'],
  ['notices', 'Notices'],
  ['foia', 'Making a Request'],
  ['forms', 'Forms'],
  ['about', 'About the Department'],
  ['careers', 'Employment'],
  ['contact', 'Contact'],
];

export default function Frame({ section, onDisclaimer, children }: { section: string; onDisclaimer: () => void; children: ReactNode }) {
  const [q, setQ] = useState('');
  return (
    <div className="site">
      <a className="skip" href="#content" onClick={(e) => { e.preventDefault(); document.getElementById('content')?.focus(); }}>
        Skip to content
      </a>
      <header className="site-head">
        <a href="#/" className="site-name">
          <img src="assets/exhibits/seal-white.png" alt="" width={74} height={74} />
          <span>
            <b>Department of Metaphysical Sciences</b>
            <small>Electronic Reading Room</small>
          </span>
        </a>
        <form
          role="search"
          onSubmit={(e) => {
            e.preventDefault();
            window.location.hash = `#/index?q=${encodeURIComponent(q.trim())}`;
          }}
        >
          <label htmlFor="site-q">Search documents</label>
          <input id="site-q" value={q} onChange={(e) => setQ(e.target.value)} />
          <button type="submit">Search</button>
        </form>
      </header>
      <div className="site-body">
        <nav className="site-nav" aria-label="Main">
          <ul>
            {NAV.map(([id, name]) => (
              <li key={id}>
                <a href={`#/${id}`} aria-current={section === id ? 'page' : undefined}>
                  {name}
                </a>
              </li>
            ))}
          </ul>
          <h2>Documents by subject</h2>
          <ul className="small">
            {CATEGORIES.map((c) => (
              <li key={c.id}>
                <a href={`#/index?cat=${c.id}`}>{c.name}</a>
              </li>
            ))}
          </ul>
        </nav>
        <main id="content" tabIndex={-1}>
          {children}
        </main>
      </div>
      <footer className="site-foot">
        <p>
          <a href="#/foia">Freedom of Information Act</a> | <a href="#/notices">Notices</a> | <a href="#/contact">Contact</a> |{' '}
          <button type="button" onClick={onDisclaimer}>
            Disclaimer
          </button>
        </p>
        <p>Department of Metaphysical Sciences, Washington, D.C. Page last changed December 11, 2026.</p>
      </footer>
    </div>
  );
}
