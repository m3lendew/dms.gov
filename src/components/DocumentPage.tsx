import { CATEGORIES, DOCS, longDate, pageStamp, relatedDocs, shortDate, type Doc } from '../lib/records';
import Paper from './Paper';

function Step({ doc, label }: { doc?: Doc; label: string }) {
  return doc ? (
    <a href={`#/doc/${doc.no}`} title={doc.title}>
      {label}
    </a>
  ) : (
    <span>{label}</span>
  );
}

export default function DocumentPage({ doc }: { doc: Doc }) {
  const at = DOCS.indexOf(doc);
  const related = relatedDocs(doc.record);
  const category = CATEGORIES.find((c) => c.id === doc.category)!;
  const steps = (
    <p className="steps">
      <Step doc={DOCS[at - 1]} label="Previous document" /> | <Step doc={DOCS[at + 1]} label="Next document" /> | <a href="#/index">Document index</a>
    </p>
  );
  return (
    <article>
      <div className="doc-info">
        <p className="crumbs">
          <a href="#/">Reading Room</a> &gt; <a href={`#/index?cat=${category.id}`}>{category.name}</a> &gt; {doc.no}
        </p>
        {steps}
        <table className="grid facts">
          <tbody>
            <tr>
              <th scope="row">Document</th>
              <td>{doc.no}</td>
              <th scope="row">Date</th>
              <td>{longDate(doc.date)}</td>
            </tr>
            <tr>
              <th scope="row">Pages</th>
              <td>
                {doc.pages} (DMS-{pageStamp(doc.first)}
                {doc.pages > 1 && ` to ${pageStamp(doc.first + doc.pages - 1)}`})
              </td>
              <th scope="row">Status</th>
              <td>{doc.status}</td>
            </tr>
            <tr>
              <th scope="row">Exemptions</th>
              <td colSpan={3}>
                {doc.exemptions.length ? doc.exemptions.join(', ') : 'None claimed'}
                {doc.exemptions.length > 0 && (
                  <>
                    {' '}
                    (<a href="#/foia">what these mean</a>)
                  </>
                )}
              </td>
            </tr>
          </tbody>
        </table>
        <p>
          <button type="button" onClick={() => window.print()}>
            Print this document
          </button>
        </p>
      </div>
      <Paper doc={doc} />
      <div className="doc-info">
        {steps}
        {related.length > 0 && (
          <>
            <h2>Related documents</h2>
            <ul className="related">
              {related.map((d) => (
                <li key={d.no}>
                  {d.no}, {shortDate(d.date)}: <a href={`#/doc/${d.no}`}>{d.title}</a>
                </li>
              ))}
            </ul>
          </>
        )}
      </div>
    </article>
  );
}
