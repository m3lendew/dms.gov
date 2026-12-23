import type { ReactNode } from 'react';
import { CATEGORIES, DOCS, TOTAL_PAGES, docBySlug, shortDate, type Status } from '../lib/records';

const count = (s: Status) => DOCS.filter((d) => d.status === s).length;

function DocLink({ slug, children }: { slug: string; children?: ReactNode }) {
  const d = docBySlug(slug);
  return d ? <a href={`#/doc/${d.no}`}>{children ?? `${d.no}, ${d.title}`}</a> : <>{children}</>;
}

/** Documents most often asked for, listed on the front page. */
const REQUESTED = ['ashwood', 'coroner-1911', 'ward-4b-71', 'stairwell-c', 'west-wing-1014', 'eternal', 'ward-4b-mortality', 'corridor-4w-17'];

export function Home() {
  return (
    <>
      <h1>Records released under Okafor v. Department of Metaphysical Sciences</h1>
      <p>
        On September 18, 2026 the court ordered the Department to search its files for records about the deaths, injuries and disappearances of employees, research subjects and members of the public, and to post what it found.
        The records are posted here as they were filed. The Department has not corrected them.
      </p>
      <p>
        The request was made in 1998 by the wife of a Department surveyor who did not come home from work. It was refused. Her daughter filed suit in 2022.
      </p>
      <table className="grid facts">
        <tbody>
          <tr><th scope="row">Documents located</th><td>{DOCS.length}</td><th scope="row">Pages</th><td>{TOTAL_PAGES}</td></tr>
          <tr><th scope="row">Released in full</th><td>{count('Released in full')}</td><th scope="row">Released in part</th><td>{count('Released in part')}</td></tr>
          <tr><th scope="row">Withheld in full</th><td>{count('Withheld in full')}</td><th scope="row">Date posted</th><td>November 20, 2026</td></tr>
        </tbody>
      </table>
      <p>
        <b>Before you read.</b> Many of the records describe how people died, some of them children, and some include photographs. Relatives may prefer to ask for a summary by telephone.
      </p>

      <h2>Documents by subject</h2>
      <table className="grid">
        <thead>
          <tr><th scope="col">Subject</th><th scope="col">Documents</th><th scope="col">Dates</th></tr>
        </thead>
        <tbody>
          {CATEGORIES.map((c) => {
            const list = DOCS.filter((d) => d.category === c.id);
            const [a, b] = [list[0]?.year, list[list.length - 1]?.year];
            return (
              <tr key={c.id}>
                <td><a href={`#/index?cat=${c.id}`}>{c.name}</a></td>
                <td className="num">{list.length}</td>
                <td>{a === b ? a : `${a} to ${b}`}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
      <p><a href="#/index">See the full index of documents</a></p>

      <h2>Frequently requested</h2>
      <ul className="related">
        {REQUESTED.flatMap((s) => docBySlug(s) ?? []).map((d) => (
          <li key={d.no}>
            {shortDate(d.date)}: <a href={`#/doc/${d.no}`}>{d.title}</a>
          </li>
        ))}
      </ul>

      <h2>About the notes</h2>
      <p>
        The court appointed a special master to read the records before release. The special master’s notes are printed on the last page of some documents. They are not part of the originals, and the Department does not agree with all of them.
      </p>
    </>
  );
}

const EXEMPTIONS: [string, string][] = [
  ['(b)(1)', 'Information properly classified in the interest of national defense or foreign policy.'],
  ['(b)(3)', 'Information that another law forbids an agency to release.'],
  ['(b)(5)', 'Advice and drafts exchanged within or between agencies before a decision, and communications with lawyers.'],
  ['(b)(6)', 'Personnel, medical and similar files, where release would be a clearly unwarranted invasion of personal privacy.'],
  ['(b)(7)(A)', 'Law enforcement records whose release could interfere with a proceeding that is still open.'],
  ['(b)(7)(C)', 'Law enforcement records whose release could be an unwarranted invasion of personal privacy.'],
  ['(b)(7)(E)', 'Law enforcement records that would disclose techniques or procedures.'],
];

export function Foia() {
  return (
    <>
      <h1>Making a Request</h1>
      <p>The Freedom of Information Act (5 U.S.C. 552) gives any person the right to ask for the records of a federal agency. You do not have to say why you want them.</p>
      <h2>What to send</h2>
      <ol>
        <li>A letter describing the records. Give dates, places and names where you can.</li>
        <li>Your name and a postal address. We do not reply by telephone.</li>
        <li>The most you are willing to pay in fees. The first 100 pages and two hours of searching are free.</li>
        <li>If the records are about a person who has died, proof of death. An obituary is enough.</li>
        <li>If the records are about a person who is missing, see the next section.</li>
      </ol>
      <h2>Records about missing persons</h2>
      <p>
        The Department treats a missing person as living. Records about a living person are released only with that person’s written consent. If you cannot obtain the person’s consent, you may ask again when the person has been declared dead.
      </p>
      <h2>How long it takes</h2>
      <p>
        The law allows 20 working days. As of November 2026 the average for a simple request is 214 working days, and for a complex request 9 years. The oldest open request is dated April 12, 1998 (<DocLink slug="foia-0412" />).
      </p>
      <h2>Exemptions</h2>
      <p>Parts of a record may be blacked out. The reason is printed on or beside the bar.</p>
      <table className="grid">
        <thead><tr><th scope="col">Exemption</th><th scope="col">Covers</th></tr></thead>
        <tbody>
          {EXEMPTIONS.map(([k, v]) => <tr key={k}><td className="nowrap">{k}</td><td>{v}</td></tr>)}
        </tbody>
      </table>
      <h2>Appeals</h2>
      <p>You may appeal within 90 days of our reply. Appeals are decided by the office that made the first decision.</p>
    </>
  );
}

const NOTICES: [string, string, ReactNode][] = [
  ['December 11, 2026', 'Reading room closed December 24 to January 1', 'The public reading room will be closed. Letters will be opened on January 4, 2027.'],
  ['December 4, 2026', 'Letters to families returned', 'The court ordered that the family of each person named in the release be told by letter before the records were posted. Of 188 letters, 61 were returned by the Post Office and 23 were delivered to addresses where nobody of that name had lived. If you have found a relative in these records and did not have a letter from us, call the Family Liaison line.'],
  ['November 24, 2026', 'Correction', 'The number of pages stated in the press notice of November 20 was wrong. Five documents had been left out because they are withheld. They have been added to the index.'],
  ['November 20, 2026', 'Release posted', <>The records ordered in <i>Okafor</i> are now in the <a href="#/index">Document Index</a>.</>],
  ['October 30, 2026', 'Extension refused', 'The Department asked for six more months to find out whether four of the persons named are alive. The court refused.'],
  ['September 18, 2026', 'Order to search', 'All offices are to keep records of any kind relating to injury, death or absence. Offices that have already begun this year’s disposal are to stop.'],
  ['June 2, 2026', 'Stairwell C', <>Stairwell C at Annex B is closed to the public. Visitors to the reading room should use the elevator or Stairwell A. (<DocLink slug="stairwell-c" />)</>],
  ['January 15, 2026', 'Proposed disposal of records', 'The Department proposes to destroy visitor registers for Annex B older than 15 years. Comments were invited until February 16, 2026. None was received. The registers were destroyed on February 2, 2026.'],
];

export function Notices() {
  return (
    <>
      <h1>Notices</h1>
      <dl className="notices">
        {NOTICES.map(([date, head, text]) => (
          <div key={date}>
            <dt><span>{date}</span> {head}</dt>
            <dd>{text}</dd>
          </div>
        ))}
      </dl>
    </>
  );
}

export function About() {
  return (
    <>
      <h1>About the Department</h1>
      <p>
        The Department of Metaphysical Sciences was established by executive directive in 1912, after the deaths at Ashwood, Hollis County, the previous October. Its duty is to investigate occurrences that no other agency has authority over.
        Its budget is not published. It has not testified before Congress since 1977.
      </p>
      <h2>History</h2>
      <table className="grid">
        <tbody>
          <tr><td className="nowrap">1911</td><td>A federal survey party finds 411 of the 412 residents of Ashwood dead (<DocLink slug="ashwood" />).</td></tr>
          <tr><td className="nowrap">1912</td><td>The Department is established.</td></tr>
          <tr><td className="nowrap">1913</td><td>Ashwood is removed from public maps, to discourage visitors.</td></tr>
          <tr><td className="nowrap">1954</td><td>Bureau of Acoustic &amp; Electromagnetic Telemetry (BAET) formed.</td></tr>
          <tr><td className="nowrap">1965</td><td>ArchIve formed to study programs that behave like persons, and persons who behave like programs.</td></tr>
          <tr><td className="nowrap">1971</td><td>Office of Ontological Topology formed. Four patients are killed on Ward 4B (<DocLink slug="ward-4b-71" />).</td></tr>
          <tr><td className="nowrap">1975</td><td>The office of Director is replaced by an Executive Board of seven. Members’ names are not released.</td></tr>
          <tr><td className="nowrap">1988</td><td>Office of Unindexed Records (ONEUR) formed.</td></tr>
          <tr><td className="nowrap">2009</td><td>The night custodian of the Records Room is killed (<DocLink slug="west-wing-1014" />). The room is not staffed at night after this date.</td></tr>
          <tr><td className="nowrap">2025</td><td>Ward 4B closed (<DocLink slug="ward-4b-mortality" />).</td></tr>
        </tbody>
      </table>
      <h2>Offices</h2>
      <ul>
        <li>Executive Board Secretariat</li>
        <li>Office of General Counsel</li>
        <li>Office of Inspector General (vacant)</li>
        <li>Office of Internal Security, and Unit 924 (Asset Recovery)</li>
        <li>ArchIve, including CSI-04</li>
        <li>Bureau of Acoustic &amp; Electromagnetic Telemetry</li>
        <li>Office of Ontological Topology</li>
        <li>Office of Neurological Research</li>
        <li>Office of Unindexed Records</li>
        <li>Facilities</li>
      </ul>
      <h2>Employees who have died in service</h2>
      <p>
        A plaque in the Main Building lobby lists employees who have died in service. It has space for 40 names and was filled in 1996. A second plaque has been requested.
      </p>
    </>
  );
}

export function Contact() {
  return (
    <>
      <h1>Contact</h1>
      <table className="grid">
        <tbody>
          <tr><th scope="row">Letters</th><td>Records Officer, Department of Metaphysical Sciences, Annex B, Washington, D.C.</td></tr>
          <tr><th scope="row">Reading room</th><td>(202) 555-0142. Monday to Friday, 9:30 to 3:30, except federal holidays. Visitors are escorted. Please leave when the clerk does.</td></tr>
          <tr><th scope="row">Family Liaison</th><td>(202) 555-0167. Have ready the full name and the last date on which you spoke to the person.</td></tr>
          <tr><th scope="row">Inspector General</th><td>(202) 555-0119. This line is not answered at present. Messages are kept.</td></tr>
          <tr><th scope="row">Press</th><td>The Department does not have a press office.</td></tr>
        </tbody>
      </table>
      <p>The Department does not accept electronic mail.</p>
      <h2>If you have been contacted by the Department</h2>
      <p>
        An employee who visits you will show a card with a photograph and a four-digit number. The Department does not telephone at night and does not use the names of relatives who have died. If a caller does either, hang up, and call the reading room the next morning.
      </p>
    </>
  );
}

const JOBS: [string, string, string, string][] = [
  ['0305-A', 'Night Records Custodian, Annex B', 'GS-5', 'Open until filled. First advertised November 2, 2009.'],
  ['0621-C', 'Nursing Assistant (Nights)', 'GS-4', 'Closed. Position abolished March 2025.'],
  ['0819-F', 'Surveyor, Field Operations', 'GS-9', 'Open. Two-person teams. Applicants with dependants are asked to say so.'],
  ['4749-B', 'Maintenance Mechanic, Sublevels', 'WG-10', 'Open until filled.'],
  ['0303-D', 'Clerk, Sublevel 1', 'GS-3', 'Not open. The position is occupied.'],
];

export function Careers() {
  return (
    <>
      <h1>Employment</h1>
      <p>The Department is an equal opportunity employer. Applicants must be United States citizens and must be able to work alone.</p>
      <table className="grid">
        <thead><tr><th scope="col">Number</th><th scope="col">Position</th><th scope="col">Grade</th><th scope="col">Status</th></tr></thead>
        <tbody>
          {JOBS.map(([n, t, g, s]) => <tr key={n}><td className="nowrap">{n}</td><td>{t}</td><td className="nowrap">{g}</td><td>{s}</td></tr>)}
        </tbody>
      </table>
      <p>Applications are made by letter. Give the names of everyone who lives with you, and their ages.</p>
      <h2>Benefits</h2>
      <p>
        Annual leave, sick leave, health insurance and a pension. Life insurance is provided at no cost and is compulsory. The beneficiary may be changed at any time by the employee, or after the employee’s last day by the Department.
      </p>
    </>
  );
}

const FORMS: [string, string, ReactNode][] = [
  ['DMS-7', 'Volunteer Participation Agreement', <>No longer used. (<DocLink slug="consent-form-dms-7">Copy in this release</DocLink>)</>],
  ['DMS-12', 'Household Listing', 'Completed by every employee each January.'],
  ['DMS-15', 'Audiovisual Item Record', 'Internal use.'],
  ['DMS-31', 'Statement of Witness', 'Supplied by the interviewer. The witness is not given a copy.'],
  ['DMS-44', 'Report of Investigation', 'Internal use.'],
  ['DMS-60', 'Report of Fatality', 'Order in pads of 50.'],
  ['DMS-60-S', 'Report of Fatality (Continuation Sheet, Multiple)', 'Order in pads of 100.'],
  ['DMS-71', 'Request for Return of Personal Effects', 'Must be received within 30 days of the death. Families are told of the death within 45 days.'],
  ['DMS-90', 'Record of Seized Property', 'Internal use.'],
  ['DMS-118', 'Privacy Waiver (Person Who Cannot Sign)', 'Signed by the attending officer.'],
];

export function Forms() {
  return (
    <>
      <h1>Forms</h1>
      <p>Forms may be ordered by letter from the reading room. They cannot be filled in on this site.</p>
      <table className="grid">
        <thead><tr><th scope="col">Form</th><th scope="col">Name</th><th scope="col">Remarks</th></tr></thead>
        <tbody>
          {FORMS.map(([n, t, r]) => <tr key={n}><td className="nowrap">{n}</td><td>{t}</td><td>{r}</td></tr>)}
        </tbody>
      </table>
    </>
  );
}

export function NotFound() {
  return (
    <>
      <h1>Page Not Found</h1>
      <p>
        There is no page at this address. The document may have been renumbered. Try the <a href="#/index">Document Index</a>.
      </p>
    </>
  );
}
