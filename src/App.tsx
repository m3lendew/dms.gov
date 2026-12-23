import { useCallback, useEffect, useState } from 'react';
import Disclaimer from './components/Disclaimer';
import DocumentIndex from './components/DocumentIndex';
import DocumentPage from './components/DocumentPage';
import Frame from './components/Frame';
import { About, Careers, Contact, Foia, Forms, Home, NotFound, Notices } from './components/Pages';
import { fetchPaper } from './components/Paper';
import { docByNo } from './lib/records';

const SEEN = 'dms-notice-read';

/** Addresses look like #/doc/DMS-0042 so that every page can be linked and the Back button works. */
function readRoute() {
  const [path, query = ''] = window.location.hash.replace(/^#\/?/, '').split('?');
  return { path, query: new URLSearchParams(query) };
}

function seen(): boolean {
  try {
    return sessionStorage.getItem(SEEN) === '1';
  } catch {
    return false;
  }
}

const TITLES: Record<string, string> = {
  '': 'Reading Room', index: 'Document Index', about: 'About the Department', foia: 'Making a Request', notices: 'Notices', contact: 'Contact', careers: 'Employment', forms: 'Forms',
};

export default function App() {
  const [route, setRoute] = useState(readRoute);
  const [notice, setNotice] = useState(() => !seen());

  useEffect(fetchPaper, []);

  useEffect(() => {
    const go = () => setRoute(readRoute());
    window.addEventListener('hashchange', go);
    return () => window.removeEventListener('hashchange', go);
  }, []);

  const [section, no] = route.path.split('/');
  const doc = section === 'doc' && no ? docByNo(no.toUpperCase()) : undefined;

  useEffect(() => {
    const name = doc ? `${doc.no} ${doc.title}` : (TITLES[section] ?? 'Page Not Found');
    document.title = `${name} - Department of Metaphysical Sciences`;
  }, [doc, section]);

  useEffect(() => {
    window.scrollTo(0, 0);
  }, [route.path]);

  const done = useCallback(() => {
    try {
      sessionStorage.setItem(SEEN, '1');
    } catch {
      /* Private windows may refuse storage; the notice is then shown again. */
    }
    setNotice(false);
    window.scrollTo(0, 0);
  }, []);

  if (notice) return <Disclaimer onDone={done} />;

  let page;
  if (doc) page = <DocumentPage key={doc.no} doc={doc} />;
  else if (section === '') page = <Home />;
  else if (section === 'index') page = <DocumentIndex query={route.query} />;
  else if (section === 'about') page = <About />;
  else if (section === 'foia') page = <Foia />;
  else if (section === 'notices') page = <Notices />;
  else if (section === 'contact') page = <Contact />;
  else if (section === 'careers') page = <Careers />;
  else if (section === 'forms') page = <Forms />;
  else page = <NotFound />;

  return (
    <Frame section={doc ? 'index' : section} onDisclaimer={() => setNotice(true)}>
      {page}
    </Frame>
  );
}
