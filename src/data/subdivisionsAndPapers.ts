export interface ResearchPaper {
  id: string;
  docNumber: string;
  title: string;
  authors: string;
  division: string;
  date: string;
  classification: string;
  abstract: string;
  sections: {
    heading: string;
    paragraphs: string[];
  }[];
  findingsNote: string;
  crossLinks: { slug: string; label: string }[];
  /** Other papers shown as "See also". */
  relatedPaperIds?: string[];
  /** The next paper in reading order ("Continued in"). */
  continuedIn?: string;
}

import { EXTENDED_PAPERS } from './extendedPapers';

const BASE_PAPERS: ResearchPaper[] = [
  {
    id: 'dms-wp-1965-04',
    docNumber: 'DMS-STD-65-04',
    title:
      'Trial Feasibility Memo: Substitution of Software State Machines for Physical Containment (Charter Justification)',
    authors: 'Dr. Edwin Feiner, Rear Adm. Grace Halpern, Dr. Joseph R. Rhyne',
    division: 'Division I Planning Directorate',
    date: 'May 14, 1965',
    classification: 'CLASS 4+ REQUIRED READING',
    abstract:
      'Field engagement losses between 1912 and 1964 render conventional armed containment unsustainable. Between January and April 1965, thirty-two preliminary inference trials demonstrated that non-material threats alter behavior when confined inside rigid binary decision trees.',
    sections: [
      {
        heading: '1. Summary of Casualties & Physical Failures (1912–1964)',
        paragraphs: [
          'Of thirty-nine armed cordons erected around localized structural distortions since the 1911 Ashwood charter, thirty-one terminated in staff cardiac arrest, unprovoked mutual gunfire, or unexplained vanishing of watch personnel inside locked observation booths.',
          'Lead-lined walls do not stop acoustic echoes; high-caliber ordnance passes through non-material forms without measurable deceleration. Yet when Dr. Rhyne introduced strict procedural counting rules inside Room 14, the active subject froze for six hours attempting to satisfy the numerical parity rule before responding.',
        ],
      },
      {
        heading: '2. Rule-Based Inference Architecture',
        paragraphs: [
          'If an external environment enforces discrete states—such as grid coordinates, fixed dialogue parsing, or strict login acceptance trees—an entity attempting to reach human operators inside that environment submits to its grammar first. Containment therefore becomes a software engineering discipline rather than a ballistic one.',
          'Authority over Program code (Feiner), deployment hardware (Halpern), and entity taxonomy (Rhyne) is permanently severed across three chains of command. No single scientist may possess both the termination switch and the classification key.',
        ],
      },
      {
        heading: '3. Unresolved Hardware Risk: Upward Buffer Leakage',
        paragraphs: [
          'Warning recorded by Halpern (05/14/1965): "Do not execute live Program builds on shared consumer networks or unshielded operator workstations. An entity constrained by software rules may inspect the physical keyboard memory bus before any character enters the sandbox."',
        ],
      },
    ],
    findingsNote:
      'Approved by Executive Order 65-11. Original signed copy stored in Vault A; photographic appendix deteriorated.',
    crossLinks: [
      { slug: 'history', label: 'Charter Record (/history)' },
      { slug: 'exi-002', label: 'Buffer Leakage Case (/exi-002)' },
      { slug: 'prg-09', label: 'Daemon Drift Log (/prg-09)' },
    ],
  },
  {
    id: 'dms-wp-2011-09',
    docNumber: 'DMS-FORENSIC-12-002',
    title:
      'Forensic Hardware Audit & RAM Capture Post-Mortem: Subject Laptop "XtremeGamer11" (DEI-002)',
    authors: 'ArchIve Forensics Group · Unit 924 Liaison Desk',
    division: 'ArchIve / Section 924',
    date: 'December 19, 2012 (Appended 2024)',
    classification: 'CLASS 5 RESTRICTED · UNCONTAINED',
    abstract:
      'Physical disk imaging and memory dump reconstruction performed on recovered juvenile laptop (Owner: Luke, alias XtremeGamer11) after unauthorized domestic execution of "MCcompanion" package between 11/29/2012 and 12/03/2012.',
    sections: [
      {
        heading: '1. Crash Log Signature & File Timestamps (11/29/2012)',
        paragraphs: [
          'Primary client execution failed at 21:14 local time. Standard JVM hs_err_pid logs were overwritten with a 38-byte ASCII payload: "thank you for letting me in your home".',
          'Subsequent disk sectors show automated generation of twenty wooden sign objects clustered around world coordinates (0, 64, 0) following avatar death inside Nether coordinates. All twenty sign surfaces repeated identical text strings ("the player was alive").',
        ],
      },
      {
        heading: '2. Zero-Socket Keystroke Extraction Event (12/01/2012)',
        paragraphs: [
          'Packet captures extracted from the subject\'s router register zero outbound TCP/UDP frames during two chat-box episodes. In both instances, Luke entered sensitive strings ("Luke", and an admission of darkness phobia) into the local input bar and pressed Backspace until length reached 0 without striking Return.',
          'Host memory traces confirm DEI-002 read raw Windows keyboard hook ring buffers directly from physical RAM prior to packet assembly.',
        ],
      },
      {
        heading: '3. Cross-Reference: "Emily" & 2011 Grid Load Event',
        paragraphs: [
          'Transcript line 0412 ("you remind me of emily") matches zero known relatives of Luke. Regional missing-juvenile files from 2010–2011 list three unresolved home-computer disappearances sharing the MCcompanion installer hash. Host IP shutdown coincided with anomalous 58 Hz substation trips structurally matching the September 2011 Pacific Southwest grid collapse.',
          'Public hosting URL was seized under sealed federal warrant. Subject laptop was recovered unattended in June 2024; bedroom carpet beneath the desk showed faint circular scorch marks matching power adapter dimensions.',
        ],
      },
    ],
    findingsNote: 'The owner of the laptop was thirteen years old. His parents were not told what had been found on it.',
    crossLinks: [
      { slug: 'exi-002', label: 'DEI-002 Dossier (/exi-002)' },
      { slug: 'dashboard', label: 'Pink Chat Intercept (/dashboard)' },
      { slug: 'section-924', label: 'Seizure Protocol (/section-924)' },
    ],
  },
  {
    id: 'dms-wp-2014-03',
    docNumber: 'CSI04-MED-10-13',
    title:
      'Clinical Endurance Protocol & Physiological Logs: Project Eternal Ward 4B (Subject: xALEXTHEDESTROYER)',
    authors: 'Dr. Jeffery Steinberg (2010 Protocol) · Attending Nurse Log (2011–2025)',
    division: 'Sublevel 4 Cognitive & Sensory Isolation Section (CSI-04)',
    date: 'October 13, 2010 (Appended 2011, 2013, 2019; Ward Closure Log March 2025)',
    classification: 'CLASS 6–8 · SECTION 924 SEALED',
    abstract:
      'Medical and behavioral monitoring record covering multi-year solitary immersion of Subject A ("Alex" / xALEXTHEDESTROYER) under Project Eternal Phases 1 through 3, including involuntary Birthright ToS binding, intravenous caloric maintenance, and Corridor 4B acoustic bleed.',
    sections: [
      {
        heading: '1. Phase 1 & 2 Threshold Logs (Dec 2010 – Feb 2011)',
        paragraphs: [
          'Initial capture executed via server handshake disclaimer reassigning custody upon Birthright privilege forfeiture.',
          'Phase 1 induced reward-loop fixation via low-volume positional whispers behind trees. Phase 2 severed all outgoing client packets to personal acquaintances while injecting irregular geometric displacement and corridor scraping sounds.',
        ],
      },
      {
        heading: '2. Phase 3 Clinical Sheet: Intravenous Sustainment & Fingernail Erosion',
        paragraphs: [
          'Medical Note (04/18/2013): Subject pulse resting at 41 bpm. Peripheral awareness zero. Subject refuses oral tray; bilateral central venous catheter maintains saline and lipid emulsion continuously. Right index and middle fingernails worn down to nail bed from continuous rhythmic mouse depression ("mine bedrock", heading 000° North).',
          'Medical Note (11/09/2019): Subject no longer blinks during monitor refresh. Eyes remain dilated toward lower-center bedrock textures. Whenever external IV pump alarm beeps, subject whispers once without turning head: "don\'t stop going north".',
        ],
      },
      {
        heading: '3. Corridor 4B Audio Leak & Emergency Server Kill',
        paragraphs: [
          'Prior to premature remote shutdown by a member of the public, Ward 4B room microphones recorded three heavy exterior knocks on the steel door, rubber wheels moving down the hallway, ragged breathing at the keyboard, and an unlogged voice saying "come here I\'m here".',
          'When strike technicians unlocked Booth 4B twenty minutes post-shutdown, the chair and IV stand remained warm. The steel bedrails bore deep gouge marks on the INSIDE face of the glass.',
        ],
      },
    ],
    findingsNote: 'The photograph of Dr. Steinberg was cut from the original binder before it was produced to the Court. The Department states that this was done before 2015 and that it does not know by whom.',
    crossLinks: [
      { slug: 'eternal', label: 'Eternal Dossier & Scans (/eternal)' },
      { slug: 'section-924', label: 'Section 924 Sheet (/section-924)' },
      { slug: 'surveillance', label: 'Wifies Warning (/surveillance)' },
    ],
  },
  {
    id: 'dms-wp-2025-11',
    docNumber: 'ONEUR-CLIN-25-09',
    title:
      'Unindexed Vital Registry Audit & Spectral Transcription: DEI-009 ("Ryan" / "Riley") and DEI-004',
    authors: 'ONEUR Desk 02 · BAET Fourier Lab',
    division: 'Division VII (ONEUR) / Division IV (BAET)',
    date: 'November 22, 2025',
    classification: 'CLASS 6 INTERNAL CLINICAL RECORD',
    abstract:
      'Comparative intake sheet reconciling zero-join offline world anomalies (DEI-004) with compressed -42 dB vocal tracks isolated from leaked storage blocks (DEI-009 / Entity H). No state birth, tax, or school records match voices recorded on Track H-09.',
    sections: [
      {
        heading: '1. Physical Hardware & Vital Records Audit (DEI-004)',
        paragraphs: [
          'Host machine inspected inside Faraday Cage 2 with Wi-Fi card and RJ-45 jack physically desoldered. Local NTFS metadata inside singleplayer save directory reports Creation Date: 10/14/1911 04:21:00.',
          'Tick log captures lit redstone torches placed behind the local camera every 180 seconds alongside an unindexed entity holding empty UUID 00000000-0000-0000-0000-000000000000. At T+42 minutes, local wooden house door inside the offline save opened inward while the operator\'s hands rested visible on the desk.',
        ],
      },
      {
        heading: '2. Track H-09 Vocal Transcript & Forensic Inconsistencies',
        paragraphs: [
          'Spectrogram separation at 58.2 Hz reveals rapid, gasping speech belonging to an adult or adolescent male identifying himself as "Ryan", pleading intermittently for a sister/relative named "Riley" and repeating: "If I go back inside the house I am going to hurt them. Do not let me through the hallway."',
          'State vital statistics sweeps across all fifty states return zero matching Ryan/Riley sibling pairs at recovered IP addresses. Dental/formant spacing on Track H-09 drops by 12% mid-sentence—consistent with synthetic vocal cord approximation imitating human terror.',
        ],
      },
      {
        heading: '3. Operational Warning: Recognition Contagion',
        paragraphs: [
          'Three junior BAET transcribers who looped Track H-09 longer than four hours began insisting they remembered a sister named Riley from childhood photographs despite being only children. All three personnel remain confined to CSI-04 Observation Ward.',
        ],
      },
    ],
    findingsNote: 'The three transcribers had not been released when this document was produced. Their employer of record is a staffing agency, which believes they resigned.',
    crossLinks: [
      { slug: 'entity-h', label: 'DEI-009 Entity H File (/entity-h)' },
      { slug: 'dei-004', label: 'DEI-004 Offline Log (/dei-004)' },
      { slug: 'ashwood', label: '1911 Census Origin (/ashwood)' },
    ],
  },
  {
    id: 'dms-wp-2026-01',
    docNumber: 'OOTNC-SEIZ-26-404',
    title:
      'Confiscated Storage-Locker World Survey & Phonetic Inventory Log: Case D3rLord3 / Avery',
    authors: 'OOTNC Field Desk · Unit 924 Asset Recovery',
    division: 'Office of Ontological Topology (DIV-VI)',
    date: 'February 18, 2026',
    classification: 'CLASS 7–8 EYES ONLY',
    abstract:
      'Cartographic and frame-by-frame forensic teardown of abandoned laptop retrieved by AveryTheMayo and cloud footage confiscated from Derek Hutchins (D3rLord3). Documents impossible subterranean scale, left-turn corridor behavior, and uncataloged ocular manifestations behind the Yellow Gate.',
    sections: [
      {
        heading: '1. Subterranean Geometry & Left-Turn Event Log',
        paragraphs: [
          'Shaft descent below Y=-64 extends indefinitely without encountering bedrock floor. Book item recovered inside tunnel chest bears handwritten rule: "Whatever you do, at the crossroads, don\'t turn left." A row of numbers on the last page reads, by position in the alphabet, "RVN AVERY ITS HERE."',
          'Frame inspection at timestamp 14:22 confirms subject D3rLord3 ignored his own rule, turned left down an unlit gallery, and stood frozen for 8.4 seconds facing a cracked yellow gate emitting pale asymmetrical reflections resembling multiple human irises.',
        ],
      },
      {
        heading: '2. Phonetic Masking & Inventory Cross-Contamination',
        paragraphs: [
          'OOTNC cryptolinguistics records handle "D3rLord3" as phonetic substitution ("Der Lord" -> "The Lord in Yellow" / Carcosa cipher). Transient inventory packet headers captured 3 frames prior to disconnection contain raw strings "Levi" and "Hummer"—matching maritime user Hummer5718 on Detachment IX watchlists.',
          'Cloud folder belonging to Derek Hutchins was locked and copied to Unit 924 Vault C within 48 hours of external broadcast. Status of Derek Hutchins\' physical person remains unverified; apartment lease vacated mid-month with laptop power supply still plugged into wall outlet.',
        ],
      },
      {
        heading: '3. Scale Boundary Warning',
        paragraphs: [
          'Department Threat Scale (Classes 1–9) assumes anomalies reside inside terrestrial infrastructure or software nodes. Entities observed behind the Yellow Gate treat entire local worlds as narrow apertures looking outward into the room containing the monitor.',
        ],
      },
    ],
    findingsNote:
      'Drive link permanently replaced with Unit 924 seizure banner. The account holder was not served with notice of the seizure.',
    crossLinks: [
      { slug: 'hutchins', label: 'Hutchins Seizure File (/hutchins)' },
      { slug: 'exi-014', label: '1994 Shaft Telemetry (/exi-014)' },
      { slug: 'dashboard', label: 'Decode A1Z26 String (/dashboard)' },
    ],
  },
  {
    id: 'dms-wp-2026-04',
    docNumber: 'DET9-INT-26-023',
    title:
      'Hydrophone Buoy 09 Acoustic Report & Synchronized 4/4 Header Trace (thevex.syndicate)',
    authors: 'Detachment IX Acoustic Desk · Unit 924 Intercept Desk',
    division: 'Detachment IX (PSBOU) / Unit 924',
    date: 'April 09, 2026',
    classification: 'CLASS 6–8 INTELLIGENCE BRIEF',
    abstract:
      'Correlation of Pacific Buoy 09 deep-trench sonar shadows (EXI-023) with ocean-biome file dumps traced to Hummer5718 and four synchronized external dispatches sent by thevex.syndicate@gmail.com.',
    sections: [
      {
        heading: '1. Buoy 09 Abyssal Telemetry (-4,820 Meters)',
        paragraphs: [
          'Starting 01/04/2026, hydrophone 09 registered a 36 Hz mechanical groan repeating every 58.0 seconds directly beneath a 410-meter sonar shadow moving counter to deep currents. Audio waveform overlays match ambient noise buried inside corrupted ocean chunks uploaded from Hummer5718.',
          'No naval vessel, geological fault, or whale species accounts for the vertical chunk drop-off or metallic scraping captured on Buoy 09 at 04:24 UTC.',
        ],
      },
      {
        heading: '2. Synchronized 4/4 Email Header Trace (Lomedy / ZachOBuilds / Render / Wifies)',
        paragraphs: [
          'SMTP logs confirm four identical-interval transmission bursts originating from thevex.syndicate@gmail.com targeting four unrelated civilian operators: broadcast tape corruption (Lomedy), synthetic subject awareness (ZachOBuilds), host-resident parasitic executable (Render), and pelagic Leviathan coordinates (Wifies). All four threads terminated cleanly on synchronized 4/4 markers.',
          'Crucial Counter-Intelligence Note: Wifies\' workstation has remained under continuous Unit 924 packet capture since the 2025 Eternal shutdown. Unit 924 firewalls did NOT intercept or block thevex.syndicate prior to delivery—indicating either deliberate routing approval by an unidentified Class 9 Executive Board seat or external network penetration superior to Section 924 encryption.',
        ],
      },
    ],
    findingsNote: 'The Department declined to say whether the four recipients were told that their mail had been read.',
    crossLinks: [
      { slug: 'leviathan', label: 'Buoy 09 Dossier (/leviathan)' },
      { slug: 'entity-h', label: 'Open Slot Comparison (/entity-h)' },
      { slug: 'surveillance', label: 'Wifies Audit Docket (/surveillance)' },
    ],
  },
  {
    id: 'dms-wp-1998-02',
    docNumber: 'BAET-HIST-98-02',
    title:
      'Coroner Discrepancy Audit: Oct 1911 Ashwood Clocks, Nov 1983 Reel 44, and Aug 1994 Unit 03 Telemetry',
    authors: 'Dr. R. K. Mercer (Missing Since May 1998)',
    division: 'BAET / OOTNC Historical Desk',
    date: 'April 02, 1998',
    classification: 'CLASS 5 ARCHIVAL FILE',
    abstract:
      'Side-by-side instrumentation log establishing identical 04:19 clock halts and bedrock audio echoes across three Department incidents spanning eighty-three years.',
    sections: [
      {
        heading: '1. Comparative Instrument Log (1911 · 1983 · 1994)',
        paragraphs: [
          '10/18/1911 (Ashwood): Every pendulum, pocket watch, and railway gauge stopped at 04:19. Stoves warm. 412 names in town register; 411 bodies coffined. Wet ink on the blotter at the clerk’s desk.',
          '11/19/1983 (EXI-007 Reel 44): Empty anechoic microphone recorded dead clerk voice at 00:01:03 warning of presence already seated behind desk chair. Destruction order dated 04:19.',
          '08/08/1994 (EXI-014 Unit 03): Three cartographers entered Annex C sub-basement stairs. Final radio ping at Day 11 (-11,400m) timestamped 04:19: "WE CAN HEAR OTHER PEOPLE ON THE STAIRS. BELOW US."',
        ],
      },
      {
        heading: '2. Addendum Attached by Night Shift (05/21/1998)',
        paragraphs: [
          'Dr. R. K. Mercer did not exit Vault B following archive signature on April 2. Security badge swipe registered outbound at 04:19 on May 19—three weeks after his office chair was found empty with his spectacles folded neatly atop this printout.',
        ],
      },
    ],
    findingsNote:
      'Author status field not updated pending a finding of death, which has not been sought.',
    crossLinks: [
      { slug: 'ashwood', label: 'Ashwood 1911 File (/ashwood)' },
      { slug: 'exi-007', label: 'Reel 44 Transcript (/exi-007)' },
      { slug: 'exi-014', label: 'Unit 03 Map Log (/exi-014)' },
    ],
  },
];

/* Threads the original papers into the extended corpus. */
const BASE_PAPER_LINKS: Record<string, { continuedIn: string; relatedPaperIds: string[] }> = {
  'dms-wp-1965-04': { continuedIn: 'dms-wp-1972-11', relatedPaperIds: ['dms-wp-2019-01', 'dms-wp-2007-12'] },
  'dms-wp-1998-02': { continuedIn: 'dms-wp-2001-04', relatedPaperIds: ['dms-wp-1972-11', 'dms-wp-1989-03'] },
  'dms-wp-2011-09': { continuedIn: 'dms-wp-2014-03', relatedPaperIds: ['dms-wp-2016-05'] },
  'dms-wp-2014-03': { continuedIn: 'dms-wp-2016-05', relatedPaperIds: ['dms-wp-2005-08', 'dms-wp-2009-10'] },
  'dms-wp-2025-11': { continuedIn: 'dms-wp-2026-01', relatedPaperIds: ['dms-wp-1989-03'] },
  'dms-wp-2026-01': { continuedIn: 'dms-wp-2026-04', relatedPaperIds: ['dms-wp-1984-09'] },
  'dms-wp-2026-04': { continuedIn: 'dms-wp-2019-01', relatedPaperIds: ['dms-wp-2005-08'] },
};

/** All papers, in chronological order by document id. */
export const RESEARCH_PAPERS: ResearchPaper[] = [
  ...BASE_PAPERS.map((p) => ({ ...p, ...(BASE_PAPER_LINKS[p.id] ?? {}) })),
  ...EXTENDED_PAPERS,
].sort((a, b) => a.id.localeCompare(b.id));
