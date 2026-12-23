import type { CategoryId, Doc } from '../lib/records';
import PHOTO_LIST from './photoList.json';

/*
 * How each document is printed: the kind of paper it is, who it is from and to,
 * and what is attached to it.
 */
export type Kind = 'memo' | 'form' | 'letter' | 'minutes' | 'report' | 'plain';

export interface Exhibit {
  src: string;
  caption: string;
  alt: string;
}

export interface PaperMeta {
  kind: Kind;
  /** Issuing office, printed under the Department name. */
  office?: string;
  from?: string;
  to?: string;
  /** Form number and name, for printed forms. */
  form?: string;
  formTitle?: string;
  boxes?: [string, string][];
  sign?: { name: string; title: string };
  /** The original is stained; described by the scanning clerk. */
  stain?: string;
  exhibits?: Exhibit[];
  /** Scanned pages that fill a sheet of their own. */
  plates?: Exhibit[];
}

const X = 'assets/exhibits/';
const pic = (name: string, caption: string, alt: string): Exhibit => ({ src: `${X}${name}.jpg`, caption, alt });

const INVESTIGATION = { kind: 'form' as Kind, form: 'DMS FORM 44', formTitle: 'REPORT OF INVESTIGATION' };
const PROTOCOL = { kind: 'form' as Kind, form: 'DMS FORM 21', formTitle: 'SUMMARY OF HUMAN-SUBJECT STUDY' };

const META: Record<string, Partial<PaperMeta>> = {
  ashwood: { kind: 'plain', office: 'UNITED STATES GEOLOGICAL SURVEY\nAshwood Party, Hollis County', sign: { name: 'E. T. Marsh', title: 'Surveyor in Charge' } },
  'coroner-1911': { kind: 'plain', office: 'OFFICE OF THE CORONER\nHOLLIS COUNTY', sign: { name: 'A. J. Whitcomb', title: 'Coroner' } },
  'memo-hs-47': { kind: 'memo', office: 'Office of the Director', from: 'Director', to: 'Medical Officer; Office of Security; Legal Counsel' },
  'tracer-series-w': { ...PROTOCOL, office: 'Medical Officer, Ward 4B', boxes: [['Series', 'W'], ['Subjects', '18'], ['Consent obtained', 'NOT SOUGHT'], ['Status', 'CLOSED']] },
  'cohort-n': { ...PROTOCOL, office: 'Office of Occupational Health', boxes: [['Series', 'N'], ['Subjects', '61'], ['Consent obtained', 'NOT INFORMED'], ['Status', 'TERMINATED']] },
  'county-jail-contract': { kind: 'memo', office: 'Contracts Branch', from: 'Contracting Officer', to: 'File, DMS-C-66-04' },
  'ward-4b-71': {
    ...INVESTIGATION, office: 'Office of Internal Security',
    boxes: [['Case no.', '71-0819'], ['Offense', 'HOMICIDE (4)'], ['Place', 'WARD 4B'], ['Status', 'CLOSED']],
    exhibits: [pic('ward', 'Ward 4B, looking north from the night desk. Taken 08/20/71 after removal of the deceased.', 'Row of empty metal beds with restraint straps, lit by a camera flash')],
    sign: { name: 'C. Dressler', title: 'Investigator' },
  },
  'records-order-73-14': { kind: 'memo', office: 'Office of the Director', from: 'Director', to: 'Records Officers; Division Heads' },
  obituaries: { kind: 'plain', office: 'BAET\nCLIPPINGS FILE' },
  'room-15': { kind: 'memo', office: 'Facilities', from: 'Chief of Facilities', to: 'File' },
  'retreat-74': { ...INVESTIGATION, office: 'Office of Security', boxes: [['Case no.', '74-1128'], ['Offense', 'NONE'], ['Place', 'HOLLIS CO.; NEW YORK'], ['Status', 'CLOSED']] },
  'congress-reply-77': { kind: 'letter', office: 'Office of the Director', to: 'The Chairman\nSubcommittee on Health and Scientific Research\nUnited States Senate\nWashington, D.C. 20510', sign: { name: 'J. Sayre', title: 'Director' } },
  'exp-77-s': { ...PROTOCOL, office: 'Bureau of Acoustic & Electromagnetic Telemetry', boxes: [['Series', 'S'], ['Subjects', '5'], ['Deaths', '2'], ['Status', 'TERMINATED']], sign: { name: 'R. Calloway, Ph.D.', title: 'Principal Investigator' } },
  'consent-form-dms-7': { kind: 'form', form: 'DMS FORM 7', formTitle: 'VOLUNTEER PARTICIPATION AGREEMENT', office: '', boxes: [['Rev.', '7/81'], ['Copies', '1 (FILE)']] },
  'exp-82-d': {
    ...PROTOCOL, office: 'Office of Neurological Research', boxes: [['Series', 'D'], ['Subjects', '6'], ['Deaths', '0'], ['Status', 'CLOSED']],
    exhibits: [pic('tank', 'Tank TK-1 with lid raised, Sublevel 2. Taken 11/24/82, one hour after Session 6.', 'Open rectangular tank in a tiled basement room, dark spots on the floor beside it')],
    sign: { name: 'H. Moss, Ph.D.', title: 'Principal Investigator' },
  },
  'exi-007': { kind: 'report', office: 'Bureau of Acoustic & Electromagnetic Telemetry' },
  'lift-3-1987': {
    kind: 'form', form: 'DMS FORM 60', formTitle: 'REPORT OF FATALITY', office: 'Facilities',
    boxes: [['Report no.', 'FAC-87-03'], ['Employee', 'DELACROIX, R.'], ['Place', 'FREIGHT LIFT 3'], ['Next of kin told', 'YES (FALL)']],
  },
  'canteen-87': {
    ...INVESTIGATION, office: 'Office of Internal Security', boxes: [['Case no.', '87-1102'], ['Offense', 'HOMICIDE'], ['Place', 'SUBLEVEL 1 CANTEEN'], ['Status', 'CLOSED']],
    exhibits: [pic('canteen', 'Sublevel 1 canteen at 06:10, 11/02/87. Place 412 is out of frame, at rear.', 'Long tables set with hundreds of plates and cups, running back into darkness')],
    sign: { name: 'C. Dressler', title: 'Investigator' },
  },
  'exp-91-m': { ...PROTOCOL, office: 'Office of Neurological Research', boxes: [['Series', 'M'], ['Subjects', '12'], ['Injuries', '3'], ['Status', 'DISCONTINUED']], sign: { name: 'A. Vance, M.D.', title: 'Principal Investigator' } },
  'copy-room-94': {
    ...INVESTIGATION, office: 'Office of Internal Security', boxes: [['Case no.', '94-0303'], ['Offense', 'HOMICIDE'], ['Place', 'COPY ROOM 2B'], ['Status', 'CLOSED']],
    exhibits: [pic('copier', 'Copy Room 2B, 03/03/94. Sheets on floor are items E-02, 301 to 309.', 'Photocopier with raised lid; sheets of paper on the floor, each showing a dark oval')],
    sign: { name: 'N. Orlov', title: 'Investigator' },
  },
  'headcount-audit': { kind: 'plain', office: 'RECORDS RECONCILIATION\nMONTHLY RETURN' },
  'exi-014': { kind: 'report', office: 'Office of Ontological Topology' },
  'exp-95-c': { ...PROTOCOL, office: 'Office of Neurological Research', boxes: [['Series', 'C'], ['Subjects', '20'], ['Deaths', '6'], ['Status', 'CLOSED']] },
  'ethics-board': { kind: 'minutes', office: 'Ethics Review Board' },
  'stairwell-c': { kind: 'report', office: 'Office of Ontological Topology' },
  'minutes-1999': { kind: 'minutes', office: 'Executive Board' },
  'minutes-99-10': { kind: 'minutes', office: 'Executive Board' },
  'ashwood-census-413': { kind: 'memo', office: 'Office of Unindexed Records', from: 'Document Examiner', to: 'Records Officer' },
  'y2k-terminal-99': {
    ...INVESTIGATION, office: 'Office of Internal Security', boxes: [['Case no.', '99-1231'], ['Offense', 'NONE (DEATH)'], ['Place', 'TERMINAL 41, SL 2'], ['Status', 'CLOSED']],
    exhibits: [pic('terminal', 'Terminal 41, 01/01/00, after removal. Keyboard retained as evidence; the one shown is a replacement.', 'Desk with an old computer monitor and keyboard, an empty chair, and a paper cup')],
  },
  'settlement-schedule': { kind: 'memo', office: 'Office of General Counsel', from: 'General Counsel', to: 'Executive Board' },
  'dms-99-p-results': { kind: 'report', office: 'Office of Unindexed Records' },
  'phone-directory': { kind: 'plain', office: 'INTERNAL TELEPHONE DIRECTORY' },
  'os-98-u': { kind: 'memo', office: 'Office of Ontological Topology', from: 'Chief, Survey Desk', to: 'Survey Desk; Chief of Facilities' },
  'os-98-u-01': { kind: 'report', office: 'Office of Ontological Topology, Survey Desk' },
  'os-98-u-04': { kind: 'report', office: 'Office of Ontological Topology, Survey Desk' },
  'os-98-u-06': { kind: 'report', office: 'Office of Ontological Topology, Survey Desk' },
  'os-98-u-09': { kind: 'report', office: 'Office of Ontological Topology, Survey Desk' },
  'os-98-u-11': { kind: 'report', office: 'Office of Ontological Topology, Survey Desk' },
  'os-98-u-13': { kind: 'report', office: 'Office of Ontological Topology, Survey Desk' },
  'os-98-u-19': { kind: 'report', office: 'Office of Ontological Topology, Survey Desk' },
  'os-98-u-20': { kind: 'report', office: 'Office of Ontological Topology, Survey Desk' },
  'os-98-u-close': { kind: 'memo', office: 'Office of Ontological Topology', from: 'Chief, Survey Desk', to: 'Director; Census Reconciliation (ONEUR)' },
  'section-924': { kind: 'memo', office: 'Executive Board Secretariat', from: 'Secretary to the Board', to: 'All Division Heads' },
  'coop-2001': { kind: 'memo', office: 'Office of the Director', from: 'Continuity Officer', to: 'Executive Board' },
  'patriot-215': { kind: 'memo', office: 'Office of Security', from: 'Chief of Security', to: 'Director' },
  'dhs-transfer-2002': { kind: 'minutes', office: 'Executive Board' },
  'foia-0412': { kind: 'letter', office: 'Office of Unindexed Records', to: '[[6|22]]\n[[6|28]]\n[[6|19]]', sign: { name: 'Records Officer', title: 'ONEUR' } },
  'exi-031': { kind: 'report', office: 'CSI-04, Sublevel 4' },
  'katrina-2005': { kind: 'memo', office: 'Field Operations Division', from: 'Chief, Field Operations', to: 'Director' },
  'exi-019': { kind: 'report', office: 'CSI-04, Sublevel 4' },
  'b4-recovery': {
    kind: 'form', form: 'DMS FORM 60', formTitle: 'REPORT OF FATALITY', office: 'CSI-04, Sublevel 4',
    boxes: [['Report no.', 'CSI-04-B4'], ['Employee', 'KESSLER, M.'], ['Place', 'BOOTH B4'], ['Next of kin told', 'YES (CARDIAC)']],
    exhibits: [pic('booth', 'Booth B4, 06/20/08, 04:40, after removal. Marks on the glass are as found.', 'Small dark room with one chair facing a black window covered in groups of scratched tally marks')],
  },
  'west-wing-1014': {
    kind: 'form', form: 'ME FORM 12', formTitle: 'AUTOPSY PROTOCOL', office: 'Copy furnished by the County Medical Examiner',
    boxes: [['ME no.', '09-1014'], ['Name', 'PRUITT, HAROLD J.'], ['Age / sex', '58 / M'], ['Manner', 'SEE LAST PAGE']],
    stain: 'STAIN ON ORIGINAL. NOT TESTED.',
    exhibits: [pic('corridor-far', 'Corridor 4-W, 10/14/09, 07:25. The Records Room is the door at the far end. The corridor had been cleared.', 'Office corridor in a flash photograph; at the far end, in the light, something dark is standing')],
  },
  'h1n1-clinic-2009': { kind: 'memo', office: 'Medical Office', from: 'Medical Officer', to: 'Director; Program TETHER' },
  'sign-in-log': { kind: 'plain', office: 'ANNEX B FRONT DESK\nVISITOR REGISTER' },
  personnel: { kind: 'plain', office: 'OFFICE OF PERSONNEL\nREGISTRY EXTRACT' },
  'ig-report-2011': { kind: 'report', office: 'Office of Inspector General' },
  eternal: { kind: 'memo', office: 'CSI-04, Sublevel 4', from: 'J. Steinberg, Ph.D.', to: 'Executive Board' },
  'eternal-page-2': { kind: 'plain' },
  'eternal-page-3': { kind: 'plain' },
  'tether-cover': { kind: 'report', office: 'Program TETHER' },
  incidents: { kind: 'report', office: 'Facilities' },
  'exi-002': { kind: 'report', office: 'ArchIve Forensics Group' },
  'insider-threat-2013': { kind: 'memo', office: 'Office of Security', from: 'Chief of Security', to: 'All Employees' },
  'town-hall-13': {
    ...INVESTIGATION, office: 'Office of Internal Security', boxes: [['Case no.', '13-0419'], ['Offense', 'HOMICIDE'], ['Place', 'ASHWOOD TWP.'], ['Status', 'OPEN']],
    stain: 'STAIN ON ORIGINAL. NOT TESTED.',
    exhibits: [pic('doorway', 'Town Hall, 10/18/13, 05:02. Taken by Surveyor Lindqvist from the road. Surveyor Rourke as found.', 'Night flash photograph of a wooden building; a man stands motionless in the open doorway')],
    sign: { name: 'N. Orlov', title: 'Investigator' },
  },
  'lindqvist-leave': { kind: 'memo', office: 'Occupational Health', from: 'Occupational Health Officer', to: 'Office of Personnel' },
  'opm-breach-2015': { kind: 'memo', office: 'Office of Security', from: 'Chief of Security', to: 'All Employees' },
  'corridor-4w-17': {
    ...INVESTIGATION, office: 'Office of Internal Security', boxes: [['Case no.', '17-0306'], ['Offense', 'NONE (DEATH)'], ['Place', 'CORRIDOR 4-W'], ['Status', 'CLOSED']],
    exhibits: [
      pic('corridor-one', 'Corridor 4-W camera, 03/12/17, 23:06:14.', 'Dark corridor; a single figure walking away toward a lit section'),
      pic('corridor-two', 'Corridor 4-W camera, 03/13/17, 09:41:50.', 'The same corridor; a second figure is now directly behind the first'),
      pic('corridor-empty', 'Corridor 4-W camera, 03/15/17, 06:45:02, after removal.', 'The same corridor, empty'),
    ],
  },
  'inquest-shelf-9': { kind: 'plain', office: 'VAULT A\nSHELF LIST' },
  'shutdown-2019': { kind: 'memo', office: 'Office of the Director', from: 'Executive Officer', to: 'Executive Board' },
  'covid-ward-2020': { kind: 'memo', office: 'Clinical Director, Ward 4B', from: 'Clinical Director', to: 'All Ward Staff' },
  'ahi-response-2021': { kind: 'memo', office: 'Office of General Counsel', from: 'General Counsel', to: 'File' },
  'aaro-datacall-2023': { kind: 'memo', office: 'Office of General Counsel', from: 'General Counsel', to: 'File' },
  'maintenance-log': { kind: 'plain', office: 'FACILITIES DISPATCH\nWORK ORDER EXTRACT' },
  'nurse-statement': { kind: 'form', form: 'DMS FORM 31', formTitle: 'STATEMENT OF WITNESS', office: 'Unit 924', boxes: [['Date', '03/19/2025'], ['Name', '[[6|16]]'], ['Sworn', 'NO'], ['Counsel present', 'NO']] },
  'ward-4b-mortality': { kind: 'report', office: 'CSI-04, Sublevel 4', exhibits: [pic('ward', 'Ward 4B, 03/14/25, before removal of beds. Same camera position as 1971.', 'Row of empty beds with restraint straps')] },
  'room-14': { kind: 'plain', office: 'FACILITIES\nROOM HISTORY CARD' },
  surveillance: { kind: 'memo', office: 'Unit 924', from: 'Chief, Unit 924', to: 'Watch Officers' },
  hutchins: { kind: 'form', form: 'DMS FORM 90', formTitle: 'RECORD OF SEIZED PROPERTY', office: 'Unit 924', boxes: [['Seizure no.', '26-0404'], ['Owner', '[[6|14]]'], ['Owner notified', 'NO'], ['Warrant', 'NONE']] },
  'unresolved-04': { kind: 'memo', office: 'Unit 924', from: 'Chief, Unit 924', to: 'Executive Board Secretariat' },
  'vhs-notice': { kind: 'form', form: 'DMS FORM 15', formTitle: 'AUDIOVISUAL ITEM RECORD', office: 'Records', boxes: [['Item', 'AV-0117'], ['Format', 'VHS'], ['Length', '9 MIN 40 SEC'], ['Condition', 'FAIR']] },
};

const plate = (name: string, alt: string): Exhibit => ({ src: `assets/paper/plates/${name}.webp`, caption: '', alt });

const PLATES: Record<string, Exhibit[]> = {
  ashwood: [plate('map-1911', 'Pen sketch map of Ashwood. A figure is written beside each house. A plot by the road is marked: here 411. A later pencil note by one house reads: smoke, every morning.')],
  'coroner-1911': [plate('registry-1911', 'Last leaf of the township register, entries 397 to 412. Each person is marked present except D. Orme, the clerk. Entry 412 has been written over until the paper has worn through.')],
  'ward-4b-71': [plate('chart-1971', 'Night observation chart for eleven beds. A twelfth column has been ruled in by hand. At 4 a.m. it is marked asleep, and at 4:10, up. Remarks: Counted again at 4. Twelve. I have helped them to keep watch. Quiet now.')],
  obituaries: [plate('clipping-1974', 'Newspaper death notices taped to a sheet. The last item thanks the co-workers of Louise Hargrove for a telephone call that sounded like her. A red pencil note reads: who called the family.')],
  'exp-82-d': [plate('eeg-1982', 'EEG recording. Six channels fall flat part way across and the heartbeat fades. The eighth channel, marked spare, grows stronger. A note reads: this one is not plugged in.')],
  'copy-room-94': [
    plate('prints-1994', 'Fingerprint card for Lorraine Petrakis. All ten impressions are smooth, without ridges. Result: no record of this person under any name. A pencil note reads: her handwriting is on my birthday card.'),
    plate('body-1994', 'Body diagram, L. Petrakis. Bruising to the neck, burns to the face, and the pads of all ten fingers removed, with the note: alive for this.'),
  ],
  'stairwell-c': [plate('stair-1997', 'Drawing of Stair C with thirteen landings. Further landings have been added above the roof in pencil, to the edge of the sheet, with times. The last note reads: ran out of sheet.')],
  'sign-in-log': [plate('register-2009', 'Visitor register. D. Orme signs in at 3:58 on most nights in the same copperplate hand. On October 14, H. Pruitt signs in one minute before.')],
  'west-wing-1014': [
    plate('ledger-2009', 'Lined ledger in ballpoint, a copy of register entries 397 to 411. Below them, in something brown that is not ink: 412, Pruitt H.'),
    plate('body-2009', 'Body diagram, H. J. Pruitt. Eleven stab wounds to the left chest, three to the throat, nine parallel cuts on the back of the right forearm. A note reads: no defense wounds.'),
  ],
  'town-hall-13': [plate('body-2013', 'Body diagram, D. Rourke. Groups of five cuts cover the chest, both forearms and both thighs. Notes read: 82 groups + 2, all shallow; none here, on the back; lividity, front side only.')],
};

/** Photographs from the later scanning batches. Each appears once its file is in the exhibits folder. */
const LATER: Record<string, Exhibit[]> = {
  ashwood: [
    pic('ashwood-street', 'Main street looking north, October 18, 1911. Glass plate. Exposure eleven seconds; nothing in the street moved.', 'Empty town street of wooden houses in fog, a lamp in every window'),
    pic('hall-1911', 'Town Hall, clerk’s desk, as found. The ink was wet.', 'Dim wooden hall with a desk, an open register and a stopped clock on the wall'),
  ],
  'coroner-1911': [pic('plot-1911', 'The plot, October 24, 1911. One stake for each interment.', 'Field in fog with rows of short wooden stakes; one stands apart')],
  'retreat-74': [
    pic('window-74', 'Room 1018, November 28, 1974, 04:10. Curtain and glass as found. Second bed was occupied.', 'Hotel room at night with two beds, a broken window and a curtain drawn outward'),
    pic('hotel-corridor', 'Added March 1998. Compare tenth-floor passage, 1974. The building was demolished in 1983. See OS-98-U, Entry 01.', 'Long empty hotel corridor with striped wallpaper and wall lamps; every door has the same number'),
  ],
  'exi-007': [pic('tape-deck', 'Recorder 2, Sublevel 2, with Reel 44 mounted. The machine is switched off.', 'Reel-to-reel tape recorder on a bench in front of a dark observation window')],
  'lift-3-1987': [pic('lift-shaft', 'Freight Lift 3, shaft from ground level, 03/02/87. Car removed. Measured depth 14.2 m.', 'View straight down a concrete lift shaft; the lamps continue far below the depth stated')],
  'exp-95-c': [pic('room-4b2', 'Room 4B-2 on the morning after the last session. Metronome left running at the request of the cardiologist.', 'Bare tiled room with twenty chairs in rows, six overturned, and one chair apart in the corner')],
  'stairwell-c': [pic('stairwell', 'Stairwell C from ground level, looking up, 03/30/97, 06:20.', 'Square concrete stairwell seen from below, its landings repeating until they are too small to count')],
  incidents: [pic('clock-0419', 'Clock, West Wing, 10/14/09. Two replacements stopped at the same position.', 'Office wall clock stopped at 4:19 on a stained wall')],
  'katrina-2005': [pic('station-2005', 'Field station, second floor, September 9, 2005. The water line is 30 cm above the floor.', 'Flooded room with metal beds, straps hanging, and scratches on the inside of a locked door')],
  'eternal-page-2': [pic('eternal-bed', 'Ward 4B, Bed 1, 03/09/25. The subject had been moved for the photograph.', 'Hospital bed facing an old television that is still on, with tubes and a game controller on the blanket')],
  'corridor-4w-17': [pic('shoes', 'Item 3, decedent’s shoes. Issued new on February 20, 2017.', 'Pair of black work shoes on an evidence sheet, the soles worn through, beside a scale')],
  'sign-in-log': [pic('front-desk', 'Annex B front desk, 03:58. The desk is unstaffed at this hour.', 'Empty lobby at night with a reception desk, a clipboard on a chain and a lit sign')],
  'os-98-u-01': [
    pic('cupboard', 'Cupboard 9, Annex C, Sublevel 1, 03/14/98. Back panel open.', 'Shallow cleaner’s cupboard; its back panel is a door standing open onto a long carpeted hotel corridor'),
    pic('hotel-corridor', 'Entry 01, looking north from the cupboard, 03/14/98. All doors are numbered 214.', 'Long empty hotel corridor with striped wallpaper and wall lamps; every door has the same number'),
  ],
  'os-98-u-04': [pic('party-room', 'Entry 04, from the door, 10/09/98. The candles were lit on entry.', 'Low panelled room with one long table laid for a children’s party, a lit cake, balloons, and nobody present')],
  'os-98-u-06': [
    pic('pool-steps', 'Entry 06-A, 08/02/99. Steps and first arches. Taken from the access panel.', 'White tiled steps with steel handrails going down into dark water, under arches that repeat out of sight'),
    pic('pool-columns', 'Entry 06-B, 08/02/99. The daylight is from the ceiling openings. The entry is on Sublevel 2.', 'Flooded white tiled hall with square columns and round openings in the ceiling'),
  ],
  'os-98-u-09': [pic('arcade', 'Entry 09, ground floor, 12/26/99.', 'Empty two-storey shopping arcade at night with lit blank signs and closed shutters')],
  'os-98-u-11': [pic('school-hall', 'Entry 11, 09/01/00, on entry. The chair is as found.', 'Dark school sports hall with a closed stage curtain and one small chair alone in the middle of the floor')],
  'os-98-u-13': [
    pic('estate-night', 'Entry 13, 11/06/01.', 'Row of plain white housing blocks with dark windows on a lawn at night'),
    pic('sea-frame', 'Entry 14, 06/11/02. From the hatch.', 'Square frame of white tiled piers standing in a calm turquoise sea with no land in sight'),
    pic('pink-room', 'Entry 16, 05/19/03. The walls are 2.35 m high. There is no ceiling.', 'Pink sitting room without a ceiling, grass growing in over the carpet, open sky above'),
  ],
  'os-98-u-19': [pic('lawn-chair', 'Entry 19, 07/04/04. From the lobby door.', 'White plastic garden chair with six balloons on a lawn at night, in front of houses with blue-lit windows')],
  'os-98-u-20': [pic('play-area', 'Entry 20, 02/17/05. The hollow is at the front of the pit.', 'Dim indoor play area with a climbing frame, a slide and a pit of plastic balls, and no children')],
  'exp-82-d': [pic('pool-steps', 'Added August 1999. Compare Tank TK-1, water analysis. See OS-98-U, Entry 06.', 'White tiled steps with steel handrails going down into dark water, under arches that repeat out of sight')],
  'section-924': [
    pic('party-room', 'Added October 1998. Not shown to the family. See OS-98-U, Entry 04.', 'Low panelled room with one long table laid for a children’s party, a lit cake, balloons, and nobody present'),
    pic('detention-room', 'Detention Annex, family room, January 22, 2004.', 'Block-walled room with a barred window, one full-length bed, one short bed and a small pair of shoes'),
  ],
  'inquest-shelf-9': [
    pic('vault', 'Vault A, Shelf 9, at the 2019 audit. Box 41 is at the end.', 'Long aisle of archive shelving under one lamp, with a single box set apart on the floor'),
    pic('school-hall', 'Filed with Body 233, September 2000. See OS-98-U, Entry 11.', 'Dark school sports hall with a closed stage curtain and one small chair alone in the middle of the floor'),
  ],
  'room-14': [
    pic('room-14', 'Room 14, 2011, through the inspection port.', 'Small room seen through a round port: desk, ledger, uncapped pen, and a chair pushed back'),
    pic('annex-night', 'Annex B, north side, 07/01/26, 03:58. Room 14 has no window on the drawings.', 'Concrete office block at night with one lit window'),
  ],
  'os-98-u-close': [
    pic('waiting-room', 'Entry 02, 05/02/98. From the entry door.', 'Empty waiting room with rows of chairs facing a closed counter, a number display and a clock'),
    pic('waiting-turned', 'Entry 18, 03/08/04. From the entry door. The number has not changed.', 'The same waiting room; every chair has been turned to face the camera'),
    pic('kitchen', 'Entry 05, 02/18/99. The kettle was boiling on entry and on leaving.', 'Windowless kitchen with a table laid for three, soup in the bowls and a kettle on a lit burner'),
    pic('bedroom', 'Entry 15, 01/30/03. The far door was not opened by the party.', 'Small papered bedroom with a turned-down bed, a lamp on, and a door standing open onto the dark'),
  ],
  'room-15': [pic('room-15', 'Room 15, Sublevel 1, November 2, 1974. Brickwork complete. Rooms 13 and 14 remain in use.', 'End of a basement corridor; the last doorway has been filled with new brick, tools and rubble in front')],
  'county-jail-contract': [pic('jail-block', 'Hollis County Jail, block used by the contractor, March 1975.', 'Two tiers of open, empty cells beside a row of tall barred windows, a steel trolley left on the floor')],
  'dms-wp-1977-02': [pic('ganzfeld', 'Reception chamber, Series G, 1976. Headphones and eye covers as used.', 'Reclining chair in a foam-lined room under red light, with headphones and two half spheres on a table')],
  'exp-77-s': [pic('vigil-room', 'Room 4B-2 from the observation side, after clearing. North-east corner at right. The marks on the ceiling tiles were made by hand.', 'Bare room with five iron beds pushed to the left wall and one chair in the empty far corner; dark marks on the ceiling tiles')],
  'dms-wp-1980-07': [pic('workshop', 'Annex B basement workshop, 1983. First frame, first night. The stool is at its usual place.', 'Basement workbench under a lamp with tools on a pegboard, a wall fan and a stool')],
  'exp-91-m': [pic('mirror-room', 'Room 2-14, February 1992. Taken between sessions.', 'Empty chair facing a wall mirror; the mirror shows a dark figure seated in it')],
  'dms-wp-1993-06': [pic('helmet-room', 'Helmet room, Sublevel 2, August 1993. The door was bolted from inside.', 'Vinyl chair beneath a hanging yellow helmet ringed with coils, beside a rack of instruments and a bolted door')],
  'dms-wp-1972-11': [pic('stone-blocks', 'Vault B2, 1972. Sample A-17 on the table, contact transducer in place.', 'Rough stone blocks with numbered tags on racks, and one block on a table under a measuring arm')],
  'dms-wp-1989-03': [pic('cassettes', 'Lead box as opened, March 1989. B-0883 removed for playback.', 'Lead box of labelled cassettes on edge, one cassette and a cut lead seal on the table in front')],
  'exi-031': [pic('screen-dark', 'Display 2, Annex A, 11/19/04. Mains disconnected. The office was locked and empty.', 'Switched-off monitor on a desk; its dark glass reflects a lit doorway and a standing figure')],
  'h1n1-clinic-2009': [pic('clinic', 'Clinic, Sublevel 1, November 13, 2009, after closing.', 'Long room with folding screens, tables with racks of blood tubes, and a row of empty chairs')],
  'headcount-audit': [pic('office-floor', 'Reconciliation floor, March 14, 1994, after removal of the desk.', 'Large open office with rows of identical steel desks and one empty space where a desk stood')],
  'records-order-73-14': [pic('incinerator', 'Incinerator room, March 12, 1973. Forty-nine boxes. Certified on Form RO-9.', 'Brick incinerator with its iron door open and embers inside, beside stacks of labelled boxes')],
  'dms-wp-2005-08': [pic('numbers-desk', 'Monitoring desk, October 14, 2009, 03:58. Group 00402 is the last line on the sheet.', 'Radio receiver showing 4119.0 under a desk lamp, with headphones, a tape recorder and a log sheet')],
  leviathan: [pic('buoy', 'Buoy 09, January 2026. Wave height 1.5 m. No vessel in the area.', 'Yellow instrument buoy leaning in a grey swell under an overcast sky')],
  'dms-wp-2011-09': [pic('laptop-room', 'Item 2 where found, June 2024. The desk had been removed by the clearance firm. Marks at right.', 'Cleared bedroom with an old laptop open on the carpet and four round scorch marks beside it')],
  'vhs-notice': [pic('training-room', 'Screening room, ArchIve Division. Tape at 8 min. 31 sec.', 'Dark room with one chair in front of a television on a trolley; the screen is plain blue')],
  'exi-014': [pic('survey-stair', 'Stairwell door, Annex C, July 1994. The tape was run out to its full length of 100 m.', 'Straight concrete stair going down without a landing, lit by bulkhead lamps until out of sight')],
  'dms-wp-2007-12': [pic('car-park', 'Parking level, 06/08/07. The space assigned to Orme is the unnumbered bay between 26 and 28.', 'Empty underground parking level with painted bays; one bay has no number and no wheel stop')],
  'cohort-n': [pic('sublevel-4', 'Sublevel 4, east passage, 1996.', 'Long concrete service passage with pipes along the ceiling and wall, some of the lamps out')],
  'tether-phase-3': [pic('tether-room', 'Terminal room 3, April 16, 1998, before the session of Subject T-19. Refreshments at left.', 'Security camera view of a room with a terminal, an empty chair and a side table with a water jug')],
};

const HAVE = new Set(PHOTO_LIST);
const PHOTOS = (slug: string) => [...(META[slug]?.exhibits ?? []), ...(LATER[slug] ?? [])].filter((e) => HAVE.has(e.src.slice(X.length)));

/** Sheets that follow the text: drawn plates, scanned pages, then photographs two to a sheet. */
export function attachmentSheets(slug: string, images: Exhibit[] = []): number {
  const photos = PHOTOS(slug).length + (slug === 'eternal' ? 0 : images.length);
  return (PLATES[slug]?.length ?? 0) + (slug === 'eternal' ? 2 : 0) + Math.ceil(photos / 2);
}

const BY_CATEGORY: Partial<Record<CategoryId, Kind>> = { reports: 'report', studies: 'report', tether: 'report', admin: 'memo' };

export function paperMeta(doc: Doc): PaperMeta {
  const m = META[doc.slug];
  return { ...m, exhibits: PHOTOS(doc.slug), plates: PLATES[doc.slug], kind: m?.kind ?? BY_CATEGORY[doc.category] ?? 'plain' };
}
