import type { ResearchPaper } from './subdivisionsAndPapers';

/*
 * Extended research corpus. Every paper names the next one in `continuedIn`;
 * the last returns to the first, so the reading order never terminates.
 */
export const EXTENDED_PAPERS: ResearchPaper[] = [
  {
    id: 'dms-wp-1972-11',
    docNumber: 'BAET-RES-72-11',
    title: 'Residual Impression Retention in Iron-Bearing Limestone: Ashwood Foundation Samples A-1 through A-40',
    authors: 'Dr. Ruth Calloway · Technician G. Iverson',
    division: 'Bureau of Acoustic & Electromagnetic Telemetry (BAET)',
    date: 'November 3, 1972 (Appended January 1973)',
    classification: 'CLASS 5 RESTRICTED',
    abstract:
      'Forty foundation blocks removed from the Ashwood Town Hall in 1913 were examined for retention of acoustic events, a proposition circulated in folk and parapsychological literature under various names and later popularized as the "stone tape" hypothesis. Twenty-three of forty samples reproduced speech-band energy when scanned with a contact transducer. Nine samples produced intelligible content.',
    sections: [
      {
        heading: '1. Background and Hypothesis',
        paragraphs: [
          'The proposition that certain mineral substrates retain an impression of events occurring near them, and release that impression under suitable conditions, is not new. The Department’s interest is narrower: whether Ashwood material retains information concerning the night of October 14, 1911.',
          'Samples were held in Anechoic Vault B2 at a constant 11°C. A phonograph-type contact transducer was drawn across the cut face of each block at 0.6 cm/s and its output recorded to an Ampex reel deck at 7.5 ips. Control blocks of the same limestone, quarried in 1970, produced no speech-band content in 40 of 40 runs.',
        ],
      },
      {
        heading: '2. Results',
        paragraphs: [
          'Intelligible content consisted almost entirely of personal names, spoken in a level register at intervals of roughly one second, in the manner of a roll being called. Three hundred and eleven distinct names were identified across all samples. All 311 appear in the 1911 Ashwood census ledger. No sample produced a name absent from the ledger.',
          'Sample A-17 produced the same roll in a second voice, 0.4 seconds behind the first, as though each name were being repeated by somebody standing nearby. Sample A-31, cut from the floor of the clerk’s office, produced a roll which ended at entry 412, followed by 41 seconds of a steel pen nib moving on paper.',
        ],
      },
      {
        heading: '3. Deviation During Run 14',
        paragraphs: [
          'Following run 14, Technician Iverson reported that the roll remained audible in Vault B2 with the transducer lifted clear of the stone. The deck was stopped and the vault cleared. On re-entry at 06:00 the following morning the room was silent.',
          'On review, the reel was found to contain seven minutes of continued roll call recorded after the deck had been stopped, ending where the tape ran out. Technician Iverson resigned in January 1973. His exit interview gives his reason for leaving as "being named."',
        ],
      },
    ],
    findingsNote:
      'Samples A-1 through A-40 remain in Vault B2. The samples include human remains exhumed in 1998 from the Ashwood plot without consent of any descendant or notice to the state. Their return has not been requested because no descendant has been told they exist.',
    crossLinks: [
      { slug: 'ashwood', label: 'Ashwood site Survey (/ashwood)' },
      { slug: 'coroner-1911', label: 'Coroner’s Inquest (/coroner-1911)' },
      { slug: 'exi-007', label: 'Reel 44 (/exi-007)' },
    ],
    relatedPaperIds: ['dms-wp-1998-02', 'dms-wp-1989-03'],
    continuedIn: 'dms-wp-1977-02',
  },
  {
    id: 'dms-wp-1977-02',
    docNumber: 'OPS-GZ-77-02',
    title: 'Ganzfeld Reception Trials, Series G: Red-Field Sensory Homogenization and the Non-Pool Image',
    authors: 'Dr. Harlan Moss · Dr. Edith Saldaña',
    division: 'Office of Perceptual Studies',
    date: 'February 22, 1977',
    classification: 'CLASS 4 · APPENDIX C WITHDRAWN',
    abstract:
      'One hundred and sixty reception sessions were conducted under standard Ganzfeld conditions. The aggregate hit rate (34% against a chance expectation of 25%) is consistent with figures reported elsewhere. Of greater concern are nineteen sessions in which receivers described, with close mutual agreement, an image not present in the target pool.',
    sections: [
      {
        heading: '1. Protocol',
        paragraphs: [
          'Receivers reclined in a sound-attenuated chamber wearing halved translucent spheres over the eyes under diffuse red light, with pink noise delivered through headphones. Following fifteen minutes of relaxation instruction, receivers reported their mentation aloud for thirty minutes. Senders were seated in Room 14, Sublevel 1, and viewed one of four sealed target images selected by random number table.',
        ],
      },
      {
        heading: '2. The Non-Pool Image',
        paragraphs: [
          'Nineteen receivers, none of whom were acquainted, described the following: a wooden room; a long counter; a large book lying open; a wall clock "with both hands nearly together, near the four"; and the impression that "somebody behind the counter is waiting for me to give my name."',
          'A photograph of the Ashwood Town Hall interior (1909) was later added to the judging set as a fifth decoy. Independent judges matched it to 17 of the 19 transcripts.',
        ],
      },
      {
        heading: '3. Sender Anomaly and Session G-141',
        paragraphs: [
          'In six of the nineteen sessions the sender recorded that the target envelope had not yet been opened. In session G-141 there was no sender. The assigned sender had been called away and Room 14 was locked for the full thirty minutes.',
          'The G-141 mentation is transcribed in full in Appendix C. It opens: "He has the book open. He is going down the names. He is getting closer to mine." The final four minutes consist of the receiver repeating his own surname at intervals of approximately one second. The receiver had no recollection of this at debrief.',
        ],
      },
    ],
    findingsNote:
      'Series G was closed in March 1977. Appendix C was withdrawn by order of Dr. J. R. Rhyne. Room 14 was reassigned for storage.',
    crossLinks: [
      { slug: 'room-14', label: 'Room 14 History (/room-14)' },
      { slug: 'ashwood', label: 'Town Hall Survey (/ashwood)' },
      { slug: 'dms-99-p-results', label: 'DMS-99-P Returns (/dms-99-p-results)' },
    ],
    relatedPaperIds: ['dms-wp-1984-09', 'dms-wp-2007-12'],
    continuedIn: 'dms-wp-1980-07',
  },
  {
    id: 'dms-wp-1980-07',
    docNumber: 'BAET-INF-80-07',
    title: 'Infrasonic Exposure at 18.9 Hz and Peripheral Figure Reports, Annex B Basement Workshop',
    authors: 'Dr. Ruth Calloway · Facilities Engineer P. Lindqvist',
    division: 'Bureau of Acoustic & Electromagnetic Telemetry (BAET)',
    date: 'July 30, 1980 (Appended 1986)',
    classification: 'CLASS 4 ADVISORY',
    abstract:
      'An extractor fan in the Annex B basement workshop was found to produce a standing wave near 18.9 Hz. Personnel in the workshop had reported unease, cold perspiration, and a gray figure at the left edge of vision. The effect is attributed in the literature to resonance of the eyeball. The Department replicated the exposure with a controlled emitter (n = 48 active, 48 sham).',
    sections: [
      {
        heading: '1. Method',
        paragraphs: [
          'A sealed-cone emitter tuned to 18.9 Hz was installed behind the workshop pegboard. Sessions of forty minutes were run double-blind with sham sessions in which the emitter was connected but unpowered. Subjects performed bench soldering tasks and were not told the purpose of the study.',
          'Investigators note that the building’s resident 58 Hz tone has a subharmonic at 19.3 Hz, within the band of effect. It could not be switched off for the sham condition.',
        ],
      },
      {
        heading: '2. Results',
        paragraphs: [
          'Active sessions: 31 of 48 subjects reported a figure at the periphery, as predicted. Sham sessions: 12 of 48 also reported a figure. This rate exceeds any accepted baseline.',
          'Descriptions were consistent across both conditions: approximately 1.8 m in height, gray, motionless, positioned at the far end of the workbench, and "facing me, but not my face. Lower. At my chest, like it was reading my badge."',
        ],
      },
      {
        heading: '3. Appended 1986: Time-Lapse Record',
        paragraphs: [
          'The emitter was removed and the fan decommissioned in 1980. Workshop personnel continued to file figure reports through 1986. In 1983 a 16 mm time-lapse camera (one frame per ten seconds) was installed facing the reported position.',
          'Over nine nights the camera recorded nothing at that position. It did record the workbench stool moving 40 cm toward that position, a few millimeters per frame, across the nine nights, as though it were being drawn closer by amounts small enough not to be noticed.',
        ],
      },
    ],
    findingsNote:
      'Workshop sealed 1986. The staff who had worked there were not told of the study or of its result.',
    crossLinks: [
      { slug: 'maintenance-log', label: 'Facilities Work Orders (/maintenance-log)' },
      { slug: 'incidents', label: 'Annex Incident Log (/incidents)' },
      { slug: 'policies', label: 'Facilities Directives (/policies)' },
    ],
    relatedPaperIds: ['dms-wp-1993-06', 'dms-wp-1996-10'],
    continuedIn: 'dms-wp-1984-09',
  },
  {
    id: 'dms-wp-1984-09',
    docNumber: 'LANTERN-CRV-84-09',
    title: 'Coordinate Remote Viewing Against Withheld Grid Reference 41-12 (Program LANTERN)',
    authors: 'Maj. T. R. Kell (Liaison) · Dr. Edith Saldaña',
    division: 'Office of Ontological Topology & Non-Euclidean Cartography (OOTNC)',
    date: 'September 18, 1984 (Appended 1991, 2019)',
    classification: 'CLASS 6 · VIEWER 004 FILE WITHDRAWN',
    abstract:
      'Six trained viewers were given an eight-digit coordinate and no other information, under protocols adapted from contemporaneous military programs. The coordinate was the centroid of the Ashwood township, omitted from federal quadrangles since 1913. Five of six viewers produced descriptions consistent with the site. One viewer’s session was terminated at minute 22.',
    sections: [
      {
        heading: '1. Protocol',
        paragraphs: [
          'Sessions lasted 45 minutes, with a monitor present who also did not know the target. Viewers progressed through Stage I–IV ideogram and sensory reporting, with Stage VI (dimensional sketching) used in selected sessions.',
        ],
      },
      {
        heading: '2. Session Summaries',
        paragraphs: [
          'Viewer 001: "Wet ground. A bell that isn’t ringing. A lot of people standing very still, all facing one way." Viewer 003 sketched a street and began numbering the figures on it, stopping at 200 "because they are too close together to count."',
          'Viewer 004: session terminated at minute 22 after the viewer stated, "They have turned around." Viewer 004 declined all subsequent coordinate taskings and requested reassignment.',
          'Viewer 006 was instructed in Stage VI to move inside the town hall. He described a clerk’s desk, an open ledger, and a pen "still going." Asked to read the most recent entry, he wrote his own name and the date of the session. The monitor’s note records that the date was written as 10-14-1911.',
        ],
      },
      {
        heading: '3. Outcomes',
        paragraphs: [
          'Viewer 004 died in 1991 in a house fire. The body was recovered from a bedroom closet, standing, facing the back wall. Carbon monoxide saturation was 4%, indicating that the viewer was not breathing when the fire began.',
          'Viewer 006 remains on the Department payroll. He has not been seen on site since 1986. His badge continues to register at 09:00 each working day. Program LANTERN was discontinued in 1985.',
        ],
      },
    ],
    findingsNote:
      'Tasking of grid reference 41-12 was suspended after two viewers were hospitalized. Neither was told the tasking had been repeated on them eleven times. Viewer transcripts are held in Vault A, Shelf 9.',
    crossLinks: [
      { slug: 'ashwood', label: 'Ashwood Ashwood site (/ashwood)' },
      { slug: 'exi-014', label: 'Dead-Reckoning Loop (/exi-014)' },
      { slug: 'personnel', label: 'Personnel Registry (/personnel)' },
    ],
    relatedPaperIds: ['dms-wp-1977-02', 'dms-wp-2019-01'],
    continuedIn: 'dms-wp-1989-03',
  },
  {
    id: 'dms-wp-1989-03',
    docNumber: 'BAET-EVP-89-03',
    title: 'Electronic Voice Phenomena on Bulk-Degaussed Cassette Stock Stored in Vault B',
    authors: 'BAET Acoustic Section · Lead Author [NAME OMITTED AT AUTHOR’S REQUEST]',
    division: 'Bureau of Acoustic & Electromagnetic Telemetry (BAET)',
    date: 'March 9, 1989 (Appended 2019)',
    classification: 'CLASS 5 RESTRICTED',
    abstract:
      'One thousand two hundred C-60 cassettes were bulk-degaussed, sealed in lead boxes, and stored in Vault B for thirty days with no recording device present. On playback, 71 cassettes contained voice-band content. Four hundred control cassettes stored off-site produced none.',
    sections: [
      {
        heading: '1. Method',
        paragraphs: [
          'Degausser output was certified before and after treatment. Each cassette was played back once before storage to confirm silence. Boxes were sealed with numbered lead seals and opened in the presence of two witnesses.',
        ],
      },
      {
        heading: '2. Content',
        paragraphs: [
          'Content consisted almost entirely of single words in a level administrative register: "present," "here," "still here," and spoken numbers in ascending order, the highest of which is 412.',
          'Cassette B-0883 contains a complete roll call of Department personnel as of March 1989. It includes four names of staff who had not yet been hired. All four joined the Department between 1993 and 2011. One of them is Dr. Jeffery Steinberg.',
        ],
      },
      {
        heading: '3. Handling',
        paragraphs: [
          'Recorded voices that match living staff are to be reported to ONEUR. They are not to be played in the presence of the person matched. Where the person matched is the listener, the listener is to stop playback and leave the room without rewinding the tape.',
        ],
      },
    ],
    findingsNote:
      'All 71 cassettes remain in Vault B. Cassette B-0883 is re-audited annually. No explanation has been offered for the four names.',
    crossLinks: [
      { slug: 'exi-007', label: 'Reel 44 Transcription (/exi-007)' },
      { slug: 'personnel', label: 'Personnel Registry (/personnel)' },
      { slug: 'obituaries', label: '1974 Obituary Clippings (/obituaries)' },
    ],
    relatedPaperIds: ['dms-wp-1972-11', 'dms-wp-2005-08'],
    continuedIn: 'dms-wp-1993-06',
  },
  {
    id: 'dms-wp-1993-06',
    docNumber: 'CSI-T-93-06',
    title: 'Weak Complex Magnetic Field Stimulation of the Temporal Lobes and the Sensed-Presence Response (Helmet Series T)',
    authors: 'Dr. Arthur Vance · Dr. Lena Ruiz',
    division: 'Sublevel 2 Neurophysiology Unit',
    date: 'June 11, 1993 (Terminated August 1993)',
    classification: 'CLASS 6 · SERIES TERMINATED',
    abstract:
      'Sixty-four subjects wore a solenoid helmet delivering burst-firing magnetic patterns over the right temporal lobe, a method described in contemporary academic work. Seventy-two percent reported a "sensed presence." The Department’s concern was not the presence but its persistence after the helmet was removed.',
    sections: [
      {
        heading: '1. Results Within Session',
        paragraphs: [
          'The presence was typically reported on the subject’s left, close, and attentive. Sham sessions (helmet unpowered) produced a 20% report rate. Neither figure is unusual.',
        ],
      },
      {
        heading: '2. Persistence',
        paragraphs: [
          'Eleven subjects reported that the presence remained after the session, including at home. Spouses of nine of these subjects were interviewed. Five reported independently that they had woken to find the subject standing in the bedroom doorway, facing the hallway, unresponsive, for periods of up to forty minutes. On waking, each subject said they had been "letting it see the house."',
          'The spouse of Subject T-22 forwarded a set of household photographs to the Department. In each, the number of figures exceeds the number of people present by one. The photographs are held by ONEUR.',
        ],
      },
      {
        heading: '3. Termination',
        paragraphs: [
          'Series T was halted in August 1993 after Subject T-41 was found at 04:26 in the Sublevel 2 helmet room, which was locked, seated and wearing the unpowered helmet. T-41 had no session scheduled and held no badge access to Sublevel 2. Asked how he had entered, T-41 stated that he had been "shown in."',
        ],
      },
    ],
    findingsNote:
      'Helmet hardware destroyed under hardware destruction policy. Series T subjects are excluded from Sublevel 4 assignment.',
    crossLinks: [
      { slug: 'exi-019', label: 'Mirror-Booth Study (/exi-019)' },
      { slug: 'dei-004', label: 'Zero-Join Observer (/dei-004)' },
      { slug: 'b4-recovery', label: 'Booth B4 Recovery (/b4-recovery)' },
    ],
    relatedPaperIds: ['dms-wp-1980-07', 'dms-wp-1996-10'],
    continuedIn: 'dms-wp-1996-10',
  },
  {
    id: 'dms-wp-1996-10',
    docNumber: 'ONEUR-SURV-96-10',
    title: 'Hypnopompic Intruder Survey of Department Staff (n = 212)',
    authors: 'ONEUR Clinical Desk',
    division: 'Office of Non-Existent & Unindexed Records (ONEUR)',
    date: 'October 30, 1996',
    classification: 'CLASS 4 · STAFF CIRCULATION PROHIBITED',
    abstract:
      'An anonymous survey of sleep paralysis among Department staff found a lifetime prevalence of 38%, several times the commonly cited population figure. Eighty-one respondents described an intruder figure. The descriptions converged to an unusual degree.',
    sections: [
      {
        heading: '1. Descriptors',
        paragraphs: [
          'The intruder in the general literature is variously described as a shadow, an old woman, or a man in a hat, and is usually reported pressing on the chest. Department respondents described a figure that stands in the bedroom doorway and does not enter.',
          'Forty-four respondents described it holding something flat against its chest: a clipboard or ledger. Nineteen described a badge clipped to its coat. Six were able to read the badge. All six reported the same text: VISITOR — ROOM 14.',
        ],
      },
      {
        heading: '2. Item 22: Did the figure speak?',
        paragraphs: [
          'Nine respondents answered yes. In all nine cases the figure asked the respondent’s name, and the respondent gave it. All nine reported no further episodes.',
          'Three of these nine no longer appear in Department personnel records and have no separation paperwork. Their payroll ended in the pay period in which they returned the survey.',
        ],
      },
    ],
    findingsNote: 'The three staff members in section 2 were not reported missing. No family inquiry was received for any of them.',
    crossLinks: [
      { slug: 'room-14', label: 'Room 14 History (/room-14)' },
      { slug: 'sign-in-log', label: 'Visitor Sign-In Sheets (/sign-in-log)' },
      { slug: 'personnel', label: 'Personnel Registry (/personnel)' },
    ],
    relatedPaperIds: ['dms-wp-1993-06', 'dms-wp-2007-12'],
    continuedIn: 'dms-wp-2001-04',
  },
  {
    id: 'dms-wp-2001-04',
    docNumber: 'OOTNC-CD-01-04',
    title: 'Collective Misrecall of the Annex B Floor Plan (Continuity Discrepancy Survey, Corridor 4-W)',
    authors: 'OOTNC Survey Desk · Dr. Edith Saldaña (consulting)',
    division: 'Office of Ontological Topology & Non-Euclidean Cartography (OOTNC)',
    date: 'April 2, 2001 (Appended 2003, 2009)',
    classification: 'CLASS 5',
    abstract:
      'One hundred and forty staff were asked to sketch the Annex B ground floor from memory. Ninety-seven drew a corridor running west from Stairwell C to a door marked RECORDS. No such corridor appears on any blueprint from 1952 to 2000. This class of shared false recollection is documented outside the Department under several names.',
    sections: [
      {
        heading: '1. Recall Detail',
        paragraphs: [
          'Respondents recalled specific features: green linoleum, a drinking fountain that hummed, and a framed photograph of a small town hung slightly too high. Facilities confirmed that the wall at that location is load-bearing poured concrete, 40 cm thick, with no void.',
        ],
      },
      {
        heading: '2. Appended 2003',
        paragraphs: [
          'Revised blueprints submitted by the HVAC contractor included Corridor 4-W, drafted in a hand the contractor could not identify. Facilities opened Work Order WO-03-0019 for ceiling tiles and lighting in the new corridor. The work order is marked "Completed." No one is recorded as having opened it.',
        ],
      },
      {
        heading: '3. Appended 2009',
        paragraphs: [
          'Corridor 4-W is walkable. The Records Room at its end was in daily use by October 2009. A resurvey of the same 140 staff found that none recalled the wall.',
        ],
      },
    ],
    findingsNote: 'Survey closed. The corridor is now on the fire evacuation plan. The photograph on its wall has not been identified.',
    crossLinks: [
      { slug: 'west-wing-1014', label: 'Records Room Homicide (/west-wing-1014)' },
      { slug: 'stairwell-c', label: 'Stairwell C Survey (/stairwell-c)' },
      { slug: 'maintenance-log', label: 'Work Order WO-03-0019 (/maintenance-log)' },
    ],
    relatedPaperIds: ['dms-wp-2009-10', 'dms-wp-2016-05'],
    continuedIn: 'dms-wp-2005-08',
  },
  {
    id: 'dms-wp-2005-08',
    docNumber: 'BAET-HF-05-08',
    title: 'Shortwave Numbers Station "ASHWOOD BELL" (4119 kHz): Transmission Log and Decode Attempt',
    authors: 'BAET Monitoring Desk',
    division: 'Bureau of Acoustic & Electromagnetic Telemetry (BAET)',
    date: 'August 9, 2005 (Appended October 14, 2009; March 2025)',
    classification: 'CLASS 5 · MONITORING DESK 24H',
    abstract:
      'A shortwave station has transmitted on 4119 kHz since at least 1962. Its format resembles other numbers stations: a bell tone, a female voice reading five-digit groups, a second bell. Direction-finding bearings taken from three listening posts converge on Annex A, Sublevel 4.',
    sections: [
      {
        heading: '1. Decode',
        paragraphs: [
          'The groups require no key. Read as decimals, they form a single count that increases by one, irregularly, over decades. Cross-referenced against Department mortality records, the count has advanced by exactly one for each death of personnel on site since 1962.',
          'The increment precedes the death by between four and nineteen minutes. As of August 2005 the count stood at 00387.',
        ],
      },
      {
        heading: '2. Appended October 14, 2009',
        paragraphs: [
          'At 03:58 the station transmitted 00402. The duty operator logged the group and telephoned the Duty Officer, who instructed the operator to remain at the desk. Custodian H. Pruitt was found dead at 07:10. Estimated time of death 04:15–04:25.',
        ],
      },
      {
        heading: '3. Appended March 2025',
        paragraphs: [
          'On the night of the Ward 4B closure the station transmitted 00411. The count has not advanced since. The station has continued to transmit the next group, 00412, at irregular intervals, without increment.',
        ],
      },
    ],
    findingsNote:
      'The Monitoring Desk was closed in 2025. The frequency is no longer watched.',
    crossLinks: [
      { slug: 'west-wing-1014', label: 'Case 09-1014 (/west-wing-1014)' },
      { slug: 'ward-4b-mortality', label: 'Ward 4B Mortality (/ward-4b-mortality)' },
      { slug: 'phone-directory', label: 'Internal Telephone Directory (/phone-directory)' },
    ],
    relatedPaperIds: ['dms-wp-1989-03', 'dms-wp-2009-10'],
    continuedIn: 'dms-wp-2007-12',
  },
  {
    id: 'dms-wp-2007-12',
    docNumber: 'ONEUR-TF-07-12',
    title: 'Deliberate Thoughtform Construction: The Room 14 Clerk (Project ORME)',
    authors: 'ONEUR Working Group (8 members, names withheld)',
    division: 'Office of Non-Existent & Unindexed Records (ONEUR)',
    date: 'December 3, 2007 (Suspended 2008)',
    classification: 'CLASS 6 · PROJECT SUSPENDED',
    abstract:
      'Following the method of a well-known 1970s private study in which a group invented a fictional person and then held sittings to contact him, an ONEUR working group constructed a fictitious employee and entered him into the Department’s administrative systems. The aim was to determine whether administrative existence, without belief or ritual, produces observable effects.',
    sections: [
      {
        heading: '1. Construction',
        paragraphs: [
          'The group composed a biography: Daniel Orme, born Ashwood 1879, township clerk, keeper of the 1911 census. He was assigned a badge number, a desk in Room 14, telephone extension 0419, a payroll stub, and a parking space that was never painted.',
        ],
      },
      {
        heading: '2. Observations',
        paragraphs: [
          'Month 2: extension 0419 began receiving internal calls from unassigned extensions. Month 4: the Orme badge registered at the Room 14 reader at 03:58 nightly. Month 6: a time sheet was submitted in his name. A questioned-document examiner matched the handwriting to the final entries of the 1911 Ashwood ledger, the entries made in ink that was still wet when the surveyors arrived.',
        ],
      },
      {
        heading: '3. Attempted Retirement',
        paragraphs: [
          'The group resolved to retire Orme. Payroll was deleted, the badge deactivated, and a death certificate drafted. The badge continued to register. The death certificate was returned through interoffice mail with the cause-of-death field struck through and one word written beside it: "recounted."',
          'A subsequent archival search located an entry for "D. ORME, TWP. CLERK" in the 1910 Ashwood directory, and an obituary for the same man in 1974. The group members state that they had no prior knowledge of either. Of the eight members, two remain on staff.',
        ],
      },
    ],
    findingsNote:
      'Project ORME suspended 2008. Extension 0419 has not been disconnected because it cannot be located on the switchboard.',
    crossLinks: [
      { slug: 'room-14', label: 'Room 14 History (/room-14)' },
      { slug: 'phone-directory', label: 'Extension 0419 (/phone-directory)' },
      { slug: 'sign-in-log', label: 'Sign-In Sheets (/sign-in-log)' },
      { slug: 'obituaries', label: '1974 Obituaries (/obituaries)' },
    ],
    relatedPaperIds: ['dms-wp-2009-10', 'dms-wp-1996-10', 'dms-wp-1977-02'],
    continuedIn: 'dms-wp-2009-10',
  },
  {
    id: 'dms-wp-2009-10',
    docNumber: 'DMS-FORENSIC-09-1014',
    title: 'Forensic Review: Records Room Homicide, Corridor 4-W, Annex B (Case 09-1014, Custodian H. Pruitt)',
    authors: 'DMS Internal Forensics · County Medical Examiner (consulting)',
    division: 'Section 924 Compliance / ONEUR',
    date: 'November 30, 2009 (Reclassified 2010)',
    classification: 'CLASS 6 · RECLASSIFIED',
    abstract:
      'Night Records Custodian Harold J. Pruitt was found dead in the Records Room at the end of Corridor 4-W on October 14, 2009. The room was locked from inside. This review addresses scene evidence, bloodstain pattern analysis, and the weapon. The autopsy protocol is held separately.',
    sections: [
      {
        heading: '1. Scene',
        paragraphs: [
          'The Records Room has one door and no window. The door was locked; the only key was on the decedent’s belt clip. The corridor camera recorded no entry or exit between 22:00 and 07:10. Every analog clock in the Annex B West Wing had stopped at 04:19.',
        ],
      },
      {
        heading: '2. Bloodstain Pattern Analysis',
        paragraphs: [
          'Cast-off arcs on the ceiling and on the east filing bank indicate an assailant striking right-handed from a position 1.1 m north of the decedent. That position is occupied by filing cabinet R-7, which has been bolted to the floor since 1958 and was not disturbed.',
          'A void pattern on the wall behind the decedent’s chair, an area left clear of spatter, has the outline of a second standing person approximately 1.8 m tall. A drip trail leads from the chair to the west wall and ends at the wall, which is poured concrete.',
        ],
      },
      {
        heading: '3. Weapon',
        paragraphs: [
          'A brass letter opener engraved ASHWOOD TWP. CLERK was recovered beneath the reading table. An identical item, Evidence 1911-0233, has been held in Vault A since 1913. When checked at 09:40 the Vault A seal was intact and the item present. The two objects share the same engraving, the same tool marks, and the same wear on the left edge of the blade.',
        ],
      },
      {
        heading: '4. Disposition',
        paragraphs: [
          'The visitor sign-in sheet for the night records one entry at 03:58: D. ORME — TWP. CLERK — RECORDS. The ASHWOOD BELL station incremented at the same minute. The case was reclassified in 2010. The manner of death is recorded as "Census correction."',
        ],
      },
    ],
    findingsNote: 'Case closed by reclassification. Both letter openers are held in Vault A.',
    crossLinks: [
      { slug: 'west-wing-1014', label: 'Autopsy ME-09-1014 (/west-wing-1014)' },
      { slug: 'sign-in-log', label: 'Sign-In Sheet, Oct 14 (/sign-in-log)' },
      { slug: 'errata', label: 'Errata Sheet No. 7 (/errata)' },
    ],
    relatedPaperIds: ['dms-wp-2007-12', 'dms-wp-2001-04', 'dms-wp-2005-08'],
    continuedIn: 'dms-wp-2016-05',
  },
  {
    id: 'dms-wp-2016-05',
    docNumber: 'ARCH-HW7-16-05',
    title: 'Recursive Corridor Generation in Rendered Test Environments (ArchIve Build HALLWAY-7)',
    authors: 'ArchIve Environments Group',
    division: 'ArchIve (Arch1ve) — Computational Containment',
    date: 'May 20, 2016',
    classification: 'CLASS 6 · BUILD QUARANTINED',
    abstract:
      'ArchIve built a procedurally generated office-corridor sandbox to observe how DEI-class entities move through environments without landmarks. Human testers walked the corridors by keyboard and mouse. From build 7 onward the generator stopped producing random layouts.',
    sections: [
      {
        heading: '1. Build History',
        paragraphs: [
          'Builds 1 through 6 produced random layouts of fluorescent-lit corridors with carpet, drop ceilings, and uniform doors, the kind of empty transitional space that unsettles many people. Testers reported mild unease, which was the expected baseline.',
          'Build 7 produced a single fixed layout on every seed. Facilities identified it as the Annex B ground floor, including Corridor 4-W and the Records Room, with filing cabinet R-7 in its correct position.',
        ],
      },
      {
        heading: '2. The Ledger Texture',
        paragraphs: [
          'The Records Room in build 7 contains a desk with an open ledger. The texture does not exist in the asset files. Tester S-3 reported typing his name into the ledger. The ledger is not an interactive object, and keystroke logs confirm only that S-3 typed eleven characters and pressed Backspace eleven times.',
          'S-3 did not report for work the following day. The Room 14 badge reader registered his badge at 03:58. Room 14 was opened at 08:00 and was empty. The ledger on the desk in Room 14 was open to a new page. The page contained his name.',
        ],
      },
    ],
    findingsNote:
      'HALLWAY-7 quarantined on air-gapped storage. Tester S-3 has not been located. He was a contractor and was not reported missing.',
    crossLinks: [
      { slug: 'exi-002', label: 'DEI-002 Keyboard Extraction (/exi-002)' },
      { slug: 'dei-004', label: 'Unseeded Chunk (/dei-004)' },
      { slug: 'eternal', label: 'Experiment Eternal (/eternal)' },
      { slug: 'room-14', label: 'Room 14 (/room-14)' },
    ],
    relatedPaperIds: ['dms-wp-2001-04', 'dms-wp-2014-03', 'dms-wp-2011-09'],
    continuedIn: 'dms-wp-2019-01',
  },
  {
    id: 'dms-wp-2019-01',
    docNumber: 'ONEUR-HC-19-01',
    title: 'Annual Headcount Reconciliation, 1965–2019 (Census Drift Report)',
    authors: 'ONEUR Census Reconciliation Desk (ext. 0412)',
    division: 'Office of Non-Existent & Unindexed Records (ONEUR)',
    date: 'January 14, 2019',
    classification: 'CLASS 5 · BOARD RESPONSE ATTACHED',
    abstract:
      'In every one of 54 consecutive annual musters, the number of persons physically counted on site has exceeded payroll by exactly one.',
    sections: [
      {
        heading: '1. Method',
        paragraphs: [
          'The muster is conducted at 09:00 on the second Monday of January as a fire evacuation. Staff assemble by floor warden and are counted twice by different wardens. Badge-in totals are reconciled against payroll and the visitor sheet.',
        ],
      },
      {
        heading: '2. Results',
        paragraphs: [
          '1965: payroll 212, counted 213. 1974: payroll 288, counted 289. 1989: payroll 401, counted 402. 1999: payroll 377, counted 378. 2009: payroll 351, counted 352. 2019: payroll 314, counted 315.',
          'From 1982 the muster was conducted by name. Every name called was answered. The count still exceeded payroll by one. In 1999 staff were instructed to form a continuous chain by holding hands and the chain was counted link by link. It was one longer than the number of staff. No one reported holding an unfamiliar hand. Two staff members reported that their hand had been held more tightly than they expected.',
        ],
      },
      {
        heading: '3. Recommendation and Board Response',
        paragraphs: [
          'The desk recommended discontinuing the annual muster on the grounds that it serves no reconciliation purpose.',
          'Board response (verbatim): "Denied. The count is to continue. It is the only means we have of knowing it is still one."',
        ],
      },
    ],
    findingsNote: 'Attendance at the count is compulsory. The Department could not say why the count is taken.',
    crossLinks: [
      { slug: 'minutes-1999', label: 'Board Minutes 99-11 (/minutes-1999)' },
      { slug: 'personnel', label: 'Personnel Registry (/personnel)' },
      { slug: 'index-of-indexes', label: 'Master Records Index (/index-of-indexes)' },
    ],
    relatedPaperIds: ['dms-wp-1984-09', 'dms-wp-1972-11'],
    continuedIn: 'dms-wp-1972-11',
  },
];
