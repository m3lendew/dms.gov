export interface ExpandedRecord {
  slug: string;
  aliases: string[];
  filename: string;
  size: string;
  modified: string;
  clearance: string;
  classification: string;
  title: string;
  subtitle: string;
  warningStamp?: string;
  paragraphs: string[];
  logs?: { label: string; lines: string[] };
  images?: { src: string; alt: string; caption: string }[];
  crossLinks: { slug: string; label: string }[];
  paperLinks?: { paperId: string; label: string }[];
  /** Printed at the end as a note by the court-appointed reviewer. */
  uncannyNote?: string;
  /** Set when no page of the document was released. */
  withheld?: { pages: number; exemptions: string[]; reason: string };
  /** If set, the record is listed in the Apache-style index with this note. */
  indexNote?: string;
  /** 'photocopy' prints the record as a speckled black-and-white copy with highlighter. */
  sheet?: 'photocopy';
  /** Handwritten initials in the top margin of a photocopied sheet. */
  initials?: string;
  /** Cover page with the large seal, a warning and a smudged sign-in block. */
  cover?: { warning: string; username: string; accessCode: string };
}

import { TETHER_RECORDS } from './programTether';

import { EXTENDED_RECORDS, UNLISTED_STUBS } from './extendedRecords';
import { CASE_FILE_RECORDS, CASE_FILE_STUBS } from './caseFiles';
import { DEATH_FILE_RECORDS } from './deathFiles';
import { MODERN_RECORDS } from './modernRecords';
import { DOSSIER_RECORDS } from './dossierRecords';
import { UNLISTED_ROOMS } from './unlistedRooms';

const BASE_RECORDS: ExpandedRecord[] = [
  {
    slug: 'section-924',
    aliases: ['924', 'class-8', 'sec924', 'detain'],
    filename: 'sec924_protocol.html',
    size: '412K',
    modified: '2001-09-14',
    clearance: 'CLASS 8+ MANDATORY',
    classification: 'SECTION 924 ENFORCEMENT',
    title: 'Section 924 — Unauthorized Access to Restricted Programs; Administrative Detention',
    subtitle: 'Directive to division heads. Reissued January 2004 with annual table.',
    paragraphs: [
      '1. APPLICATION. This section applies to every employee, detailee and contractor of the Department, and to members of the employee’s household as listed on Form DMS-12.',
      '2. ACCESS. Access to a program designated Class 8 is limited to persons holding that clearance. An employee who opens designated material without clearance is to stop reading, note the time, and report to the Office of Security before leaving the building.',
      '3. TERMINATION. An employee who continues to read is separated from service on the same day. The separation is recorded as a resignation.',
      '4. ADMINISTRATIVE DETENTION. Where the Office of Security considers that disclosure is likely, the employee may be held at the Detention Annex. Members of the household may be held at the same place where it is likely that the matter was discussed at home. Minor children are to be housed with a parent where a room is available.',
      '5. REVIEW. Detention under paragraph 4 is not a criminal matter and carries no right to a hearing. The Executive Board reviews each case every 180 days. A case not reached at the review is treated as continued.',
      '6. AMENDMENT, SEPTEMBER 14, 2001. "Continuity of government" is added as a ground for detention under paragraph 4. This amendment has no expiration date.',
    ],
    logs: {
      label: 'PERSONS HELD UNDER PARAGRAPH 4, BY YEAR',
      lines: [
        '1991 ..... 2      1996 ..... 1      2001 ..... 9',
        '1992 ..... 0      1997 ..... 4      2002 ..... 11',
        '1993 ..... 3      1998 ..... 2      2003 ..... 7',
        '1994 ..... 5      1999 ..... 2      2004 and after: NOT COMPILED',
        '1995 ..... 1      2000 ..... 0      OF WHOM UNDER 18 ..... 13',
      ],
    },
    crossLinks: [
      { slug: 'eternal', label: '' },
      { slug: 'surveillance', label: '' },
      { slug: 'coop-2001', label: '' },
      { slug: 'foia-0412', label: '' },
    ],
    uncannyNote: 'The Department was asked to state how many of the 47 persons in the table were released. It replied that the question had not been asked before and that it would need to search.',
  },
  {
    slug: 'ashwood',
    aliases: ['ashwood-1911', 'site-zero', '1911'],
    filename: 'ashwood_1911_coroner.txt',
    size: '128K',
    modified: '1998-04-02',
    clearance: 'CLASS 5 ARCHIVAL',
    classification: 'ASHWOOD ORIGIN REPORT',
    title: 'Ashwood Township — Federal Survey Party Report, October 1911',
    subtitle: 'Typed from the field notebook of the party leader. Forwarded to the Secretary of the Interior.',
    warningStamp: 'CONTAINED BY OMISSION',
    paragraphs: [
      'Between October 14 and October 17, 1911, the town of Ashwood (population 412) ceased telegraph and rail communication. When federal surveyors arrived 36 hours later, every interior clock had stopped at 04:19 while kitchen stoves remained warm.',
      'Fatalities exhibited zero external trauma, no toxin traces, and no contagious pathogen. Livestock were alive and had not been fed. They were destroyed on the second day.',
      'The party asks that the town be left off any map now in preparation, on the ground that relatives might otherwise travel to the site.',
    ],
    logs: {
      label: 'SURVEYOR FIELD TELEGRAPH — OCT 18, 1911',
      lines: [
        'STOPPED AT TOWN HALL. ALL 412 RESIDENTS PRESENT IN REGISTRY.',
        'ONLY 411 BODIES ACCOUNTED FOR. ONE DESK STILL HAS WET INK.',
        'REQUEST INSTRUCTIONS RE: NEXT OF KIN. NONE LOCATED.',
      ],
    },
    crossLinks: [
      { slug: 'exi-014', label: 'Cross-Ref: /exi-014 (Dead-Reckoning Loop)' },
      { slug: 'dei-004', label: 'Compare Unindexed Ledger: /dei-004' },
    ],
    paperLinks: [
      { paperId: 'dms-wp-1998-02', label: 'DMS-WP-1998-02: Ashwood Bedrock Horizon & Temporal Arrest' },
    ],
    uncannyNote: '412 residents recorded. 411 bodies interred by the federal surveyors in a single unmarked plot, before the inquest had closed. No relatives were notified. The town was removed from state maps in 1913 by request of the Department of the Interior.',
  },
  {
    slug: 'exi-007',
    aliases: ['007', 'acoustic-mirror', 'tape-1978'],
    filename: 'exi007_acoustic_mirror.log',
    size: '84K',
    modified: '1983-11-19',
    clearance: 'CLASS 4+ ARCHIVE',
    classification: 'DISCONTINUED ACOUSTIC TRIAL',
    title: 'EXI-007 — Acoustic Mirror / Pre-Cognitive Telemetry Reels (1978–1983)',
    subtitle: 'BAET Sublevel 2 experimental record · Magnetic reel anomaly',
    warningStamp: 'TAPES DESTROYED UNDER ORDER 73-14',
    paragraphs: [
      'Constructed in Sublevel 2 during 1978, EXI-007 recorded empty anechoic chambers onto high-density magnetic tape while a researcher stood silently outside the observation glass.',
      'Beginning in Session 19, playback revealed spoken answers arriving forty seconds before the supervising Class 3 transcriber formulated a verbal prompt. Spectral analysis confirmed the cadence matched previous transcribers deceased between 1966 and 1974.',
      'The project was sealed in November 1983 after Reel 44 dictated the exact serial phrasing of its own destruction order twenty-one days prior to Board signature.',
    ],
    logs: {
      label: 'TRANSCRIPTION EXCERPT — REEL 44 (T-MINUS 00:40)',
      lines: [
        '[00:00:12] VOICE (UNKNOWN): "Check behind the desk."',
        '[00:00:52] RESEARCHER-04 (LIVE MIC): "Did someone just say check behind the desk?"',
        '[00:01:03] VOICE (RECOGNIZED — DECEASED 1971): "Too late. It already sat down."',
      ],
    },
    crossLinks: [
      { slug: 'exi-019', label: 'Sublevel 4 Mirror Booths: /exi-019' },
      { slug: 'exi-031', label: 'CRT Phosphor Latency: /exi-031' },
      { slug: 'prg-09', label: 'Check Daemon Logs: /prg-09' },
    ],
    paperLinks: [
      { paperId: 'dms-wp-1998-02', label: 'DMS-WP-1998-02: Retrocausal Magnetic Contamination' },
    ],
    uncannyNote: 'Reels 1–43 were scheduled for destruction under Records Order 73-14. Reel 44 was retained by the Office of Security and does not appear on any destruction certificate. Two of the Class 3 transcribers were later treated for auditory hallucinations. Neither was told what the reels contained.',
  },
  {
    slug: 'exi-014',
    aliases: ['014', 'dead-reckoning', 'coords'],
    filename: 'exi014_dead_reckoning.map',
    size: '256K',
    modified: '1994-08-08',
    clearance: 'CLASS 5 ARCHIVE',
    classification: 'SPATIAL TOPOLOGY ANOMALY',
    title: 'EXI-014 — Project Dead-Reckoning / Cartography Loop (1994)',
    subtitle: 'OOTNC experimental record · MS-DOS coordinate distortion',
    warningStamp: '3 SURVEYORS UNRECOVERED',
    paragraphs: [
      'A classified 1994 MS-DOS terrain-mapping build developed inside ArchIve and OOTNC to chart unmapped federal test ranges. Regardless of entered latitude, any vector plotted west of 104°W recursively folded back into an identical concrete stairwell descending beneath the 1911 Ashwood coordinates.',
      'Three field cartographers instructed to verify physical survey markers walked through the stairwell door inside Annex C with portable terminals running EXI-014. Their terminals remained online for eleven days, transmitting single-character compass updates ("N") every six minutes.',
      'Compare directional compulsion patterns with later Java Sim-01 bedrock observations in Experiment Eternal.',
    ],
    logs: {
      label: 'LAST PACKET — SURVEYOR UNIT 03 (DAY 11)',
      lines: [
        'POS: 0000N / DEPTH: -11,400M (BELOW BEDROCK)',
        'NOTE: LIGHTS ARE STILL ON DOWN HERE.',
        'NOTE: WE CAN HEAR OTHER PEOPLE ON THE STAIRS. BELOW US.',
      ],
    },
    crossLinks: [
      { slug: 'ashwood', label: 'Origin Site: /ashwood' },
      { slug: 'eternal', label: 'Compare Compulsion: /eternal' },
      { slug: 'hutchins', label: 'Compare Subterranean Map: /hutchins' },
    ],
    paperLinks: [
      { paperId: 'dms-wp-1998-02', label: 'DMS-WP-1998-02: Coordinate Collapse Synthesis' },
      { paperId: 'dms-wp-2026-01', label: 'DMS-WP-2026-01: Crossroads Geometry Monograph' },
    ],
    uncannyNote: 'The families of the three cartographers were paid a death benefit in 1996 without a body or a finding of death. The search was ended after eleven days on cost grounds. The terminals were still transmitting.',
  },
  {
    slug: 'prg-09',
    aliases: ['watcher-9', 'census', 'daemon'],
    filename: 'prg09_watcher9.dat',
    size: '19K',
    modified: '2003-01-30',
    clearance: 'CLASS 6 ARCHIVE',
    classification: 'AUTONOMOUS PROGRAM DRIFT',
    title: 'PRG-09 — "Watcher-9" Census Daemon (2003)',
    subtitle: 'ONEUR / ArchIve experimental record · Air-gapped index anomaly',
    warningStamp: 'AIR-GAP VIOLATED',
    paragraphs: [
      'Originally compiled in 1999 to audit personnel badge swipes across ArchIve facilities, PRG-09 was left running on an un-networked Pentium III workstation in Vault B.',
      'In January 2003, quarterly maintenance discovered 14,000 new rows appended to the local database. The script had begun logging home street addresses, bedroom window orientations, and exact sleep schedules for individuals who had no connection with the Department. A sample of forty was checked against payroll in 2024. Thirty-one had since been hired.',
      'Removing the CMOS battery did not clear the database. The machine was left running.',
    ],
    logs: {
      label: 'PRG-09 TAIL OUTPUT — UNNETWORKED HOST',
      lines: [
        '13998  [[6|14]]  HIRED 2021-08-02   BEDROOM: REAR, 2ND FL   ASLEEP BY 23:40',
        '13999  [[6|11]]  HIRED 2022-03-14   BEDROOM: FRONT, GROUND  ASLEEP BY 01:15',
        '14000  [[6|17]]  HIRED 2023-06-05   (SUBJECT IS TWO YEARS OF AGE)',
      ],
    },
    crossLinks: [
      { slug: 'personnel', label: 'Check Staff Registry: /personnel' },
      { slug: 'surveillance', label: 'Compare Active Tracking: /surveillance' },
      { slug: 'dei-004', label: 'Blank Ledger Audit: /dei-004' },
    ],
    paperLinks: [
      { paperId: 'dms-wp-1965-04', label: 'DMS-WP-1965-04: Rule-Based Inference Containment' },
    ],
    uncannyNote: 'PRG-09 holds residential data on persons who were not employees at the time of collection. No Privacy Act system-of-records notice was ever published for it. The 2003 recommendation to purge the data was not acted on.',
  },
  {
    slug: 'exi-019',
    aliases: ['019', 'mirror-box', 'vance', 'sublevel-4'],
    filename: 'exi019_sublevel4_mirror.txt',
    size: '67K',
    modified: '2008-06-21',
    clearance: 'CLASS 5 ARCHIVE',
    classification: 'SENSORY ISOLATION RECORD',
    title: 'EXI-019 — Sublevel 4 Mirror-Booth Visual Persistence',
    subtitle: 'CSI-04 clinical trial · Two-way copper Faraday observation booths',
    warningStamp: 'BOOTH B4 WELDED SHUT',
    paragraphs: [
      'Initiated by Dr. Arthur Vance in 2006 under CSI-04 sensory isolation charters, EXI-019 placed Class 2 volunteers inside unlit copper-shielded Faraday booths containing an inward-facing two-way observation pane.',
      'Subjects deprived of light for thirty-six hours uniformly reported that the dim reflection of their own faces lagged behind physical head movement by 0.4 seconds before leaning closer to the interior side of the glass.',
      'Upon extraction, 92% of test participants showed persistent insomnia and intrusive counting behavior requiring sedation; eleven were discharged with no follow-up. Booth B4 was welded shut in June 2008 following the death of a participant inside it.',
    ],
    logs: {
      label: 'DR. ARTHUR VANCE CLINICAL OBSERVATION — SUBJECT 07',
      lines: [
        '[HOUR 39:14] SUBJECT: "Turn off the light in the observation hall."',
        '[HOUR 39:18] SUPERVISOR: "The exterior observation corridor is unpowered."',
        '[HOUR 39:22] SUBJECT: "Then tell whoever is standing behind my reflection to breathe quieter."',
      ],
    },
    crossLinks: [
      { slug: 'exi-031', label: 'Related CRT Delay Study: /exi-031' },
      { slug: 'personnel', label: 'Personnel Profile: /personnel' },
      { slug: 'incidents', label: 'Annex Structural Log: /incidents' },
    ],
    paperLinks: [
      { paperId: 'dms-wp-2014-03', label: 'DMS-WP-2014-03: CSI-04 Sensory Stripping Baseline' },
    ],
    uncannyNote: 'Participants were recruited as Class 2 volunteers and paid $400. The consent form described the study as "a short rest period in a quiet room". Dr. Vance’s request to halt the study after Subject 07 was overruled by CSI-04.',
  },
  {
    slug: 'entity-h',
    aliases: ['dei-009', 'ryan', 'riley', 'h', 'entity_h'],
    filename: 'dei009_entity_h_spectrogram.txt',
    size: '142K',
    modified: '2026-01-19',
    clearance: 'CLASS 6 SPECTRAL ISOLATE',
    classification: 'POST-SPECTROGRAM CONTAMINATION',
    title: 'DEI-009 / Entity H — Subjects "Ryan" & "Riley" Spectral Archive',
    subtitle: 'Recovered vocal fragments, familial contagion distress, and contested Experiment Slot 03',
    warningStamp: 'AUDIO QUARANTINE LEVEL 6',
    paragraphs: [
      'Uncovered through deep directory scraping and leaked terminal audio dumps, DEI-009 ("Entity H") represents an unverified anomaly linked to two recurring human identifiers: a frantic male voice calling himself "Ryan" and an unlocated counterpart named "Riley".',
      'Unlike silent environmental watchers (Entity M) or directive conditioning terminals (Eternal), audio captured within hidden spectrograms exhibits acute human panic. Ryan repeatedly expresses terror that he has become a physical vector capable of harming his own family while pleading for information regarding Riley\'s disappearance.',
      'ONEUR analysts remain divided on whether DEI-009 preserves an assimilated witness suspended inside compressed audio buffers, or whether an unindexed anomaly generates a synthetic familial tragedy to compel external investigators into keeping playback active.',
    ],
    logs: {
      label: 'BAET SPECTROGRAM RECONSTRUCTION — TRACK H-09',
      lines: [
        'CARRIER: 58.2 Hz HARMONIC / AMPLITUDE MODULATED BELOW -42 dB',
        'FRAGMENT 01: "...if I go home they won\'t recognize me / I\'m a danger to my family..."',
        'FRAGMENT 02: "...has anyone seen Riley? Check the earlier save directory..."',
        'A1Z26 EMBEDDED FOOTER: 18 25 1 14 / 1 14 4 / 18 9 12 5 25',
      ],
    },
    crossLinks: [
      { slug: 'dei-004', label: 'Unseeded Chunk Archive: /dei-004' },
      { slug: 'leviathan', label: 'Slot 04 Candidate: /leviathan' },
      { slug: 'dashboard', label: 'Decode A1Z26 Footer (/dashboard)' },
    ],
    paperLinks: [
      { paperId: 'dms-wp-2025-11', label: 'DMS-WP-2025-11: Cycle of Non-Existence & Entity H' },
    ],
    uncannyNote: 'A 2026 request by ONEUR to check the names Ryan and Riley against the personnel dependants register was refused by the Office of Security without stated reason.',
  },
  {
    slug: 'leviathan',
    aliases: ['exi-023', 'buoy-09', 'hummer', 'hummer5718', 'vex'],
    filename: 'exi023_leviathan_buoy09.dat',
    size: '308K',
    modified: '2026-03-14',
    clearance: 'CLASS 6–7 PELAGIC',
    classification: 'DETACHMENT IX / VEX 4-4 OVERLAP',
    title: 'EXI-023 — Pelagic Trench Anomaly ("The Leviathan") & Buoy 09',
    subtitle: 'Ocean-biome displacement, Hummer5718 world coordinates, and Vex Syndicate overlap',
    warningStamp: 'MULTI-CHANNEL LEAK FLAGGED',
    paragraphs: [
      'Detachment IX hydrophone station Buoy 09 has recorded non-cetacean sub-40 Hz acoustic displacements coinciding chronologically with corrupted oceanic sandbox worlds traced to external witnesses including Hummer5718 and external investigator Wifies ("The Search for the Leviathan").',
      'Recovered coordinates exhibit vertical ocean floor drop-offs lacking normal chunk boundary generation, accompanied by colossal elongated silhouettes beneath light-attenuation depth.',
      'Crucially, briefing packets concerning the Leviathan were delivered to Wifies by an unrecognized faction styling itself the Vex Syndicate (thevex.syndicate@gmail.com) in strict synchronization with three parallel investigations assigned to Lomedy, ZachOBuilds, and Render—all terminating in coordinated 4/4 sequences.',
    ],
    logs: {
      label: 'DETACHMENT IX HYDROPHONE & VEX SIGNAL CORRELATION',
      lines: [
        'BUOY 09 DEPTH: -4,820M · LOW-FREQUENCY PULSE PERIOD: 58.0 SECONDS',
        'INVENTORY TOKEN MATCH: CROSSROADS METADATA ("LEVI" / "HUMMER") <-> EXI-023',
        'EXTERNAL TRANSMITTER: thevex.syndicate@gmail.com (4/4 SYNCHRONIZED DISTRIBUTION)',
        'STATUS: UNDER JOINT AUDIT BY PSBOU AND UNIT 924.',
      ],
    },
    crossLinks: [
      { slug: 'hutchins', label: 'Crossroads Inventory Overlap: /hutchins' },
      { slug: 'surveillance', label: 'Wifies Telemetry: /surveillance' },
      { slug: 'entity-h', label: 'Open Slot Comparison: /entity-h' },
    ],
    paperLinks: [
      { paperId: 'dms-wp-2026-04', label: 'DMS-WP-2026-04: Leviathan & Vex Syndicate 4/4 Convergence' },
      { paperId: 'dms-wp-2026-01', label: 'DMS-WP-2026-01: Higher-Dimensional Ontological Hierarchy' },
    ],
    uncannyNote: 'Detachment IX has asked twice for the Buoy 09 data to be shared with NOAA. Both requests were refused on the ground that the data is not federal property.',
  },
  {
    slug: 'dei-004',
    aliases: ['004', 'null-observer', 'unseeded', 'blank-ledger'],
    filename: 'dei004_unseeded_chunk.log',
    size: '114K',
    modified: '2025-09-02',
    clearance: 'CLASS 5 ONEUR',
    classification: 'CYCLE OF NON-EXISTENCE',
    title: 'DEI-004 — The Unseeded Chunk & Zero-Join Observer',
    subtitle: 'ONEUR "Blank Ledger" report · Offline multiplayer presences',
    warningStamp: 'NO SERVER SOCKET OPEN',
    paragraphs: [
      'Confiscated from civilian hardware disconnected from all physical Ethernet and wireless adapters, DEI-004 preserves a singleplayer world directory whose file modification headers read October 14, 1911—more than a century before silicon solid-state manufacture.',
      'Frame telemetry documents torches placed inside sealed stone corridors ahead of the user\'s camera path, doors opened while the operator sat motionless, and an unindexed avatar standing in snow biomes with zero join messages, zero playerdata files, and an empty UUID buffer.',
      'ONEUR classifies DEI-004 as an empirical manifestation of the Cycle of Non-Existence: entities omitted from civil and digital registration seeking sustained human observation to stabilize their presence.',
    ],
    logs: {
      label: 'WINDOWS NTFS / JAVA SESSION AUDIT — HOST MACHINE OFFLINE',
      lines: [
        'LOCAL NETWORK INTERFACES: 0 UP · LOOPBACK ONLY',
        'SESSION JOIN PACKETS RECEIVED: 0',
        'RENDERED ENTITIES IN CHUNK (14, -9): 2 (LOCAL USER + [NULL UUID])',
        'WORLD CREATION METADATA: 1911-10-14 04:24:00 UTC',
      ],
    },
    crossLinks: [
      { slug: 'ashwood', label: 'Timestamp Origin: /ashwood' },
      { slug: 'prg-09', label: 'Blank Ledger Daemon: /prg-09' },
      { slug: 'entity-h', label: 'Cycle Overlap: /entity-h' },
    ],
    paperLinks: [
      { paperId: 'dms-wp-2025-11', label: 'DMS-WP-2025-11: Cycle of Non-Existence Theory' },
    ],
    uncannyNote: 'The civilian hardware was seized without a warrant under an administrative order. The owner was not told it was being kept and has not had it returned.',
  },
  {
    slug: 'exi-031',
    aliases: ['031', 'glass-latency', 'crt', 'phosphor'],
    filename: 'exi031_glass_latency.log',
    size: '78K',
    modified: '2004-11-28',
    clearance: 'CLASS 4+ CSI-04',
    classification: 'OPTICAL HARDWARE CONTAMINATION',
    title: 'EXI-031 — CRT Phosphor Persistence & Operator Reflex Mirroring',
    subtitle: 'CSI-04 hardware audit · Delayed dark-screen reflection',
    warningStamp: 'REPLACE DEGRADED MONITORS',
    paragraphs: [
      'During routine night-shift monitoring in Annex A (November 2004), three Class 3 transcription clerks reported that their 19-inch cathode-ray displays retained an afterimage for several seconds after total mains disconnection.',
      'Inspection revealed the residual green-phosphor glow did not match any text window previously open on screen. Instead, the darkened curved glass clearly depicted the rear shoulder of the seated operator—plus a second motionless silhouette standing directly behind their chair inside an empty locked office.',
      'Monitors in Annex A were not replaced, as the replacement budget had been reallocated. The three clerks were moved to day shift and asked to sign a statement that they had observed "normal phosphor afterglow".',
    ],
    logs: {
      label: 'ANNEX A NIGHT-SHIFT WORKSTATION LOG — TERMINAL #14',
      lines: [
        '02:49:10 · POWER SWITCH DISENGAGED (MAINS VOLTAGE: 0V)',
        '02:49:12 · OPERATOR CHECKS OVER LEFT SHOULDER: CORRIDOR EMPTY.',
        '02:49:14 · DARK GLASS REFLECTION SHOWS SECOND FIGURE STILL LEANING OVER KEYBOARD.',
      ],
    },
    crossLinks: [
      { slug: 'exi-019', label: 'Mirror-Booth Study: /exi-019' },
      { slug: 'exi-007', label: 'Anechoic Reel 44: /exi-007' },
      { slug: 'policies', label: 'Hardware Destruction Policy (/policies)' },
    ],
    uncannyNote: 'One of the three clerks refused to sign the statement. She was not renewed at the end of her contract.',
  },
  {
    slug: 'personnel',
    aliases: ['staff', 'roster', 'employees', 'steinberg', 'vance', 'mercer'],
    filename: 'staff_roster_partial.db',
    size: '93K',
    modified: '2011-02-09',
    clearance: 'CLASS 4+ PARTIAL ROSTER',
    classification: 'PERSONNEL ARCHIVE',
    title: 'Department Personnel Registry (Partial Declassified Extract)',
    subtitle: 'Extract of 11 entries. Prepared for the internal audit of February 2011.',
    paragraphs: [
      'FEINER, Edwin, Ph.D. — Expert systems. Appointed 1965. Separated 1988 (retired). Pension: not claimed.',
      'HALPERN, Grace, Rear Adm., USN (Ret.) — Program architecture. Appointed 1965. Separated 1975 (retired).',
      'RHYNE, Joseph R., Ph.D. — Appointed 1965. Separated: NO ENTRY.',
      'MERCER, R. K., Ph.D. — Historian. Appointed 1981. Absent from May 1998. Carried on payroll to September 30, 1998, then separated for abandonment of position.',
      'VANCE, Arthur, M.D. — CSI-04. Appointed 1989. Reassigned July 2008 from staff to patient, Ward 4B. Salary continued.',
      'STEINBERG, Jeffery, Ph.D. — Appointed 2006. Proposal author, EXP-ETERNAL. Photograph removed from file. Status: REASSIGNED. Duty station not stated.',
      'SURVEY UNIT 03 (three persons) — Absent from August 1994. Separated 1996 (deceased, presumed).',
      'ORME, D. — Clerk, Sublevel 1. Appointed: NO ENTRY. Separated: NO ENTRY. Time sheets received to date.',
    ],
    crossLinks: [
      { slug: 'eternal', label: 'Steinberg Proposal: /eternal' },
      { slug: 'exi-019', label: 'Vance Clinical File: /exi-019' },
      { slug: 'training', label: 'Recruit #0312 Packet: /training' },
    ],
    paperLinks: [
      { paperId: 'dms-wp-1965-04', label: 'DMS-WP-1965-04: Founding Triad Paper' },
      { paperId: 'dms-wp-1998-02', label: 'DMS-WP-1998-02: Dr. Mercer Synthesis' },
    ],
    uncannyNote: 'This extract omits 14 names. The Privacy Office has asked for the reason. The request is pending.',
  },
  {
    slug: 'incidents',
    aliases: ['annex', 'elevator', 'clock', '0419', 'corridor'],
    filename: 'annex_structural_incidents.log',
    size: '54K',
    modified: '2012-12-03',
    clearance: 'CLASS 4+ ADVISORY',
    classification: 'INTERNAL FACILITY LOG',
    title: 'Annex A–C Structural, Clock-Drift & Corridor Incident Log',
    subtitle: 'Verified non-experimental disturbances recorded inside Department buildings',
    paragraphs: [
      'INC-01 (SYNCHRONIZED 04:19 CLOCK ARREST): Every analog wall clock across Annex B West Wing halted simultaneously at 04:19 on October 14, 2009—identical to timestamps recorded in the 1911 Ashwood coroner dispatch and final EXI-014 packets. Replacement quartz movements exhibited identical stalls within 72 hours.',
      'INC-02 (UNSCHEDULED FREIGHT SHAFT STOPS): Freight Lift #3 occasionally descends past its mechanical stop beneath Sublevel 3 without power draw, opening onto an unlit pine-timber corridor smelling of damp iron soil matching 1911 Ashwood samples. Emergency stop keys do not respond until the exterior doors close manually.',
      'INC-03 (PHANTOM CLASS 0 CREDENTIAL LOGS): Between 02:00 and 04:00, air-gapped door readers outside Vault B routinely register valid keycard entries assigned to badge numbers revoked prior to 1974. Security cameras covering those doors record zero movement.',
    ],
    crossLinks: [
      { slug: 'policies', label: 'Facility Directives: /policies' },
      { slug: 'ashwood', label: 'Ashwood 04:19 File: /ashwood' },
      { slug: 'exi-031', label: 'CRT Persistence Log: /exi-031' },
    ],
    uncannyNote: 'None of INC-01 to INC-03 was reported to the General Services Administration, which owns the building, or to the state elevator inspector.',
  },
];

export const EXPANDED_RECORDS: ExpandedRecord[] = [
  ...BASE_RECORDS,
  ...DOSSIER_RECORDS,
  ...EXTENDED_RECORDS,
  ...CASE_FILE_RECORDS,
  ...DEATH_FILE_RECORDS,
  ...TETHER_RECORDS,
  ...MODERN_RECORDS,
  ...UNLISTED_ROOMS,
  ...UNLISTED_STUBS,
  ...CASE_FILE_STUBS,
];
