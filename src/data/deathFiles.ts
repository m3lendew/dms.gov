import type { ExpandedRecord } from './expandedArchive';

/*
 * Further death records: two homicide case files and two fatality reports.
 * Each record's `modified` stamp is the date of the latest entry it contains.
 */
export const DEATH_FILE_RECORDS: ExpandedRecord[] = [
  // ───────────────────────────── HOMICIDE ─────────────────────────────
  {
    slug: 'ward-4b-71',
    aliases: ['case-71-0819', 'halvorsen', 'night-nurse', 'ward-4b-1971'],
    filename: 'case_71-0819_ward_4b_night_staff.txt',
    size: '204K',
    modified: '1984-06-11',
    indexNote: 'Homicide, Ward 4B (Night Nurse M. Halvorsen), four decedents',
    clearance: 'CLASS 6 INTERNAL AFFAIRS',
    classification: 'HOMICIDE · CASE 71-0819 · CLOSED',
    title: 'Case 71-0819: Deaths of Four Patients, Ward 4B, Night of August 19, 1971',
    subtitle:
      'Combined report of the Office of Internal Security, the Ward 4B Medical Officer and the County Medical Examiner. Suspect: Night Nurse M. Halvorsen (confessed, deceased).',
    warningStamp: 'CLOSED — WARD STAFF NOT TO BE BRIEFED',
    paragraphs: [
      'SUMMARY. At the 06:00 handover on August 20, 1971, the day charge nurse found four of the eleven patients on Ward 4B dead in their beds (Beds 2, 5, 7 and 11). All four were lying on their backs with the blankets folded down to the waist and the hands placed palm-up on the sheet. Night Nurse Margit Halvorsen (nineteen years of service) was seated at the ward desk completing the 04:00 observations chart. She had recorded all eleven patients as "settled, sleeping." She did not resist.',
      'POSTMORTEM, ALL FOUR DECEDENTS (Dr. H. Vail, County ME). Cause of death in each case: air embolism, following injection of between 40 and 60 mL of air into the antecubital vein by syringe. Each decedent had a single fresh puncture in the left elbow and froth in the right ventricle on opening the heart under water. Time of death for all four was placed between 04:00 and 04:40.',
      'ADDITIONAL FINDINGS. In all four decedents, the upper and lower eyelids of both eyes had been sutured open to the brow and the cheek with black silk, four stitches to each lid, using a surgical curved needle from the ward dressings cart. There was bleeding into the suture tracks, so the stitching was done while the patients were alive. The corneas were dried and clouded. The ward’s suture stock was 64 stitches short.',
      'STATEMENT OF NURSE HALVORSEN (excerpt). "There are eleven beds and there are twelve in the morning. Every morning for a month I have counted twelve at four o’clock and eleven at six. I wanted them to see it come in. I wanted someone awake to say which bed it gets into. I asked them and they would not keep their eyes open, so I helped them."',
      'WARD CENSUS. The ward night census for July 18 to August 19, 1971, held by the Medical Officer, shows the 04:00 count as twelve on 31 of 33 nights. The admissions register shows eleven patients throughout. The 06:00 count is eleven on every night. Each 04:00 count was entered and initialled by Nurse Halvorsen, and countersigned by the duty Medical Officer, who could not afterward recall seeing the twelfth patient.',
      'DISPOSITION OF SUSPECT. Halvorsen was held in a side room on the ward under guard pending transfer. At about 04:30 on August 21 the guard heard her say "twelve" and nothing further. She was found seated upright on the bed with her own eyelids sutured open, four stitches to each lid, with no needle, thread or instrument in the room. The postmortem found no cause of death. There was fixed lividity on the front of the body. The ME noted that the corneas were cloudy to a degree consistent with her having kept her eyes open, without blinking, for a period of several days.',
      'MEDICAL OFFICER’S ADDENDUM, FEBRUARY 1972. Beds 2, 5, 7 and 11 have been removed from the ward and the floor where they stood has been re-tiled. The 04:00 night count has been discontinued on the advice of this office. The four families were told that the patients died in their sleep of heart failure. The Medical Officer recommends that this account not be revisited.',
    ],
    logs: {
      label: 'WARD 4B NIGHT OBSERVATION CHART, AUGUST 19–20, 1971 (TRANSCRIBED)',
      lines: [
        '00:00  11 patients. All settled.                         M.H.',
        '01:00  11 patients. All settled.                         M.H.',
        '02:00  11 patients. Bed 7 asked for the light off.        M.H.',
        '03:00  11 patients. All settled.                         M.H.',
        '04:00  12 patients. All settled, sleeping.               M.H.',
        '04:10  12 patients. Eyes open: 4.                        M.H.',
        '04:20  [entry struck through, illegible]',
        '05:00  11 patients. All settled, sleeping.               M.H.',
        '[Bed 9 patient, R. Doyle, age 71, survived. She has no memory of the night. She asked the day charge nurse who had been sitting on the end of her bed.]',
      ],
    },
    crossLinks: [
      { slug: 'ward-4b-mortality', label: 'Ward 4B Mortality Review: /ward-4b-mortality' },
      { slug: 'nurse-statement', label: 'Night Staff Statement: /nurse-statement' },
      { slug: 'copy-room-94', label: 'Records Headcount Homicide (1994): /copy-room-94' },
      { slug: 'exp-77-s', label: 'Sleep Deprivation Protocol, Room 4B-2: /exp-77-s' },
    ],
    paperLinks: [{ paperId: 'dms-wp-2019-01', label: 'CSI-04-RES-19-01: Census Drift (+1)' }],
    uncannyNote:
      'The four death certificates were signed by the Ward 4B Medical Officer, not the County ME, and give the cause as heart failure. The ME’s report was retained by the Department and was not filed with the county.',
  },
  {
    slug: 'canteen-87',
    aliases: ['case-87-1102', 'canteen', 'kessler', 'breakfast'],
    filename: 'case_87-1102_sublevel_canteen.txt',
    size: '231K',
    modified: '1995-05-02',
    indexNote: 'Homicide, Sublevel 1 Staff Canteen (Cook E. Kessler / Technician P. Hale)',
    clearance: 'CLASS 6 INTERNAL AFFAIRS',
    classification: 'HOMICIDE · CASE 87-1102 · CLOSED',
    title: 'Case 87-1102: Death of Technician P. Hale, Sublevel 1 Staff Canteen',
    subtitle:
      'Combined report of the Office of Internal Security and the County Medical Examiner. Suspect: Night Cook E. Kessler (confessed).',
    warningStamp: 'CLOSED — COUNTY HEALTH INSPECTION DECLINED',
    paragraphs: [
      'SUMMARY. At 05:30 on November 2, 1987, the day kitchen staff found the Sublevel 1 canteen laid for breakfast. All 412 places at the eleven long tables had been set with a plate of two fried eggs, two slices of bread and a cup of black coffee. The food was cold. Technician Peter Hale (Telemetry, four years of service) was seated at place 412, at the far end of Table 11, dead. Night Cook Erwin Kessler was standing at the serving hatch with a coffee pot. He told staff that they were late, and that "the others have finished."',
      'POSTMORTEM (Dr. P. Anand, County ME). Cause of death: asphyxia due to obstruction of the airway by food. The mouth, pharynx, larynx and the trachea down to the carina were packed with bread, pressed in to a density the ME compared to "a wad, not a mouthful." The total weight of bread recovered from the airway and esophagus was 1.38 kg. The mouth was held open by a tablespoon wedged vertically between the molars, which had fractured two upper teeth. The lips were split at both corners.',
      'ADDITIONAL FINDINGS. The stomach contained about 2.1 L of black coffee and the shells, but not the contents, of 22 eggs. The shell fragments had lacerated the esophageal lining along its full length. Bruising to both wrists and the back of the neck shows the decedent was held in the chair. The bruising to the left wrist does not match the span of the suspect’s hands. It matches no hand of the size of an adult. There were no defensive injuries.',
      'INTERVIEW (excerpt). Kessler stated that for eleven years he had cooked breakfast for the night shift and that "every year there are more of them eating and the same number of us." He stated that every plate in the canteen had been finished by 04:21, apart from one: "All of them ate except him. You can’t leave one plate. They wait." He stated that he did not hold the decedent’s wrist, because "I was holding the spoon."',
      'THE CANTEEN. The 411 other places were examined at 06:10. The plates held cold, untouched food. The cups were full. The fingerprints on the cups were compared with those of the night shift. No match was found for any of the 411.',
      'DISPOSITION OF SUSPECT. Kessler was found fit to plead and committed to the State Hospital, Ward C, in December 1987. Staff there report that he sets out a second plate at every meal and will not eat until it has been "finished." On January 6, 1988, the second plate was found empty.',
    ],
    logs: {
      label: 'CANTEEN NIGHT STOCK SHEET, NOVEMBER 1–2, 1987 (KESSLER)',
      lines: [
        'Eggs, received ........ 840     used ........ 824',
        'Bread, loaves ......... 60      used ........ 59',
        'Coffee, lb ............ 30      used ........ 30',
        'Covers laid ........... 412',
        'Covers eaten .......... 411',
        'Note in margin: "One left. The one at the end. He is still sitting with it."',
      ],
    },
    crossLinks: [
      { slug: 'town-hall-13', label: 'Ashwood Town Hall Homicide (2013): /town-hall-13' },
      { slug: 'coroner-1911', label: 'Ashwood Inquest, Stomach Contents (1911): /coroner-1911' },
      { slug: 'ashwood', label: 'Ashwood site: /ashwood' },
      { slug: 'sign-in-log', label: 'Night Shift Sign-In: /sign-in-log' },
    ],
    uncannyNote:
      'Kessler had reported hearing voices to Occupational Health in 1985 and 1986 and was returned to duty on both occasions. Both reports were removed from his file before the case was referred to the State.',
  },

  // ──────────────────────────── FATALITIES ────────────────────────────
  {
    slug: 'y2k-terminal-99',
    aliases: ['y2k', 'osei', 'terminal-41', 'rollover'],
    filename: 'incident_99-1231_terminal_41_sl2.txt',
    size: '312K',
    modified: '2000-02-21',
    indexNote: 'Fatality, Sublevel 2 Terminal Room (Programmer K. Osei), Year 2000 rollover',
    clearance: 'CLASS 5 RESTRICTED',
    classification: 'FATALITY · INCIDENT 99-1231 · CLOSED',
    title: 'Incident 99-1231: Death of Programmer K. Osei at Terminal 41, Night of the Year 2000 Rollover',
    subtitle:
      'Report of the Year 2000 Remediation Committee, the Office of Internal Security and the County Medical Examiner, with keystroke log extract.',
    warningStamp: 'NEXT OF KIN NOTIFIED · CAUSE: CARDIAC',
    paragraphs: [
      'SUMMARY. Programmer Kwame Osei (PRG-09 maintenance, seven years of service) volunteered to monitor the PRG-09 personnel roll through the Year 2000 rollover from Terminal 41, Sublevel 2. He signed in at 21:40 on December 30, 1999. At 00:02 on January 1, 2000, the Remediation Committee chair found him seated at the terminal with his hands on the keyboard, dead. The terminal was still accepting input.',
      'POSTMORTEM (Dr. P. Anand, County ME). Cause of death: cardiac arrhythmia, probably due to dehydration and exhaustion. Time of death was placed at between 04:00 and 05:00 on December 31, nineteen to twenty hours before he was found, by rigor, corneal clouding and core temperature, all of which agree.',
      'INJURIES TO THE HANDS. The skin and soft tissue of all ten fingertips had been worn away to the bone. The distal phalanges of both index fingers and the right middle finger were exposed and polished smooth. The wounds show no bleeding into the margins and no sign of healing, so the wear took place after death. Tissue and dried fluid were recovered from the keyboard on 71 of its 101 keys. The wrists were fixed in the typing position by rigor and could not be lifted from the keyboard without breaking it.',
      'KEYSTROKE LOG. The PRG-09 session log records continuous typing from 21:52 on December 30 to 00:01 on January 1, at a steady 41 words per minute, with no break longer than nine seconds, including the nineteen hours after death. For the first six hours the input consists of routine roll maintenance. From 04:22 on December 31 it consists of names entered into the personnel roll, one every 52 seconds, 1,378 names in all. Of these, 411 match the names in the 1911 Ashwood registry. The rest have not been identified. Several are the names of current Department staff, entered with a date of death.',
      'COMMITTEE FINDINGS. The PRG-09 rollover was completed without error. The personnel roll, which held 1,206 names at 21:00 on December 30, held 2,584 at 00:01 on January 1. The Committee resolved that the additional entries be retained "pending reconciliation" and that the roll not be reduced, on the grounds that attempts to delete entries in testing caused the deleted names to reappear with the following day’s date.',
      'SUPPLEMENTARY NOTE, FEBRUARY 2000. Four of the current staff entered into the roll on December 31 have since died, on the dates entered. The date entered for K. Osei was December 31, 1999. It was entered at 03:58, before his death.',
    ],
    logs: {
      label: 'PRG-09 SESSION LOG, TERMINAL 41 (EXTRACT)',
      lines: [
        '1999-12-31 04:18:47  ROLL.VERIFY BATCH 0411 ... OK',
        '1999-12-31 04:22:00  ROLL.ADD  ASHWOOD/0001  "ABERNATHY, J."   DOD 1911-10-14',
        '1999-12-31 04:22:52  ROLL.ADD  ASHWOOD/0002  "ABERNATHY, M."   DOD 1911-10-14',
        '1999-12-31 04:20:44  ROLL.ADD  ASHWOOD/0003  "ACRE, T."        DOD 1911-10-14',
        '...',
        '1999-12-31 10:13:32  ROLL.ADD  ASHWOOD/0411  "[NO NAME]"       DOD 1911-10-14',
        '1999-12-31 10:14:24  ROLL.ADD  DMS/0412      "ORME, D."        DOD [FIELD LEFT BLANK]',
        '...',
        '2000-01-01 00:00:00  Y2K ROLLOVER .............. COMPLETE. NO ERRORS.',
        '2000-01-01 00:00:52  ROLL.ADD  DMS/2585  [INPUT CONTINUES]',
        '2000-01-01 00:01:44  SESSION TERMINATED BY ADMINISTRATOR',
      ],
    },
    crossLinks: [
      { slug: 'prg-09', label: 'PRG-09 Watcher Daemon: /prg-09' },
      { slug: 'minutes-1999', label: 'Remediation Committee Minutes (1999): /minutes-1999' },
      { slug: 'personnel', label: 'Staff Registry: /personnel' },
      { slug: 'room-14', label: 'D. Orme, Room 14: /room-14' },
      { slug: 'tether-phase-3', label: 'Program TETHER, Subject T-41: /tether-phase-3' },
    ],
    uncannyNote:
      'Osei had worked 31 consecutive hours before the rollover shift. The Committee had approved the shift without a relief operator to save overtime. His family was told he died of a heart condition and that he was not alone.',
  },
  {
    slug: 'corridor-4w-17',
    aliases: ['corridor-4w', 'mbeki', 'courier', 'pedometer'],
    filename: 'incident_17-0306_corridor_4w.txt',
    size: '276K',
    modified: '2017-04-02',
    indexNote: 'Fatality, Corridor 4-W (Records Courier S. Mbeki), nine days in a 60 m corridor',
    clearance: 'CLASS 5 RESTRICTED',
    classification: 'FATALITY · INCIDENT 17-0306 · CLOSED',
    title: 'Incident 17-0306: Death of Records Courier S. Mbeki in Corridor 4-W',
    subtitle:
      'Facilities, Internal Security and County Medical Examiner reports, with camera log summary. Corridor 4-W is 60.2 meters long.',
    warningStamp: 'SEARCH RECORDS NOT TO BE RELEASED',
    paragraphs: [
      'SUMMARY. At 08:14 on March 6, 2017, Records Courier Samuel Mbeki (two years of service) signed out a document cart to take returns from the West Wing to the Records Room at the end of Corridor 4-W. The corridor is 60.2 meters long, straight, lit, and has one door at each end. He did not arrive. A search of the building was made on March 6 and 7. At 06:40 on March 15, a cleaner opening the West Wing door found him lying on the corridor floor about three meters inside it, dead.',
      'POSTMORTEM (Dr. P. Anand, County ME). Cause of death: dehydration and exhaustion, with rhabdomyolysis and acute kidney failure. Time of death was placed at no more than six hours before he was found. Body weight was down an estimated 14 kg from his last occupational health record. The lips and tongue were cracked and dried. The stomach was empty apart from fragments of paper, later identified as pages from the returns on his cart, about 40 sheets.',
      'INJURIES. Both shoes had been worn through at the heel and ball of the foot. The soles of both feet had been worn through the skin and fat to the plantar fascia, and on the right foot to the heel bone. The socks were fused into the wounds. Both knees showed fluid on the joint and bruising to the bone surface. There were no injuries from any assault. His fingernails had been broken off on both hands. The ME found no corresponding marks on the corridor walls or doors.',
      'PEDOMETER. The decedent wore a departmental fitness band issued under the wellbeing scheme. Its record shows continuous walking from 08:16 on March 6 to 00:51 on March 15, with rest breaks of no longer than four minutes, a total distance of 388.2 km. This is 6,448 lengths of Corridor 4-W. The band also shows the decedent’s heart rate at a constant 41 beats per minute from 04:24 on March 13 onward.',
      'CAMERA LOG. Corridor 4-W has one camera, at the mid-point, facing west. Its recording for March 6 to 15 shows the decedent passing beneath it, walking west, every 52 seconds, pushing the cart. He is never seen walking east. From March 11 he is no longer pushing the cart. From March 13 a second figure, of the same height, is seen walking one pace behind him. The second figure is not seen to pass the camera alone.',
      'SEARCH. Both doors to Corridor 4-W were opened and the corridor walked, end to end, on March 6 (twice), March 7 (three times) and March 10. Nothing was found. The cart has not been recovered.',
    ],
    logs: {
      label: 'FACILITIES MEASUREMENT, CORRIDOR 4-W (MARCH–APRIL 2017)',
      lines: [
        'Laser measure, door to door, March 16 ........ 60.2 m',
        'Tape measure, door to door, March 16 ......... 60.2 m',
        'Paces, Facilities Officer A, March 16 ........ 80',
        'Paces, Facilities Officer B, March 16 ........ 80',
        'Paces, Facilities Officer B, alone, April 1 .. 81, 82, 84, 87',
        '[Officer B was recalled on the radio at 04:24 and exited by the West Wing door, which is the door he entered by.]',
      ],
    },
    crossLinks: [
      { slug: 'west-wing-1014', label: 'Records Room Homicide (2009): /west-wing-1014' },
      { slug: 'copy-413', label: 'Returns Manifest Item: /copy-413' },
      { slug: 'stairwell-c', label: 'Stairwell C Survey (OOTNC): /stairwell-c' },
      { slug: 'phone-directory', label: 'Records Room, Ext. 0411: /phone-directory' },
    ],
    paperLinks: [{ paperId: 'dms-wp-2001-04', label: 'OOTNC-CD-01-04: Corridor Distance Anomaly' }],
    uncannyNote:
      'The camera recording was reviewed by Security on March 8, while the decedent was still alive in the corridor. The review was logged as "no anomaly". The search was not resumed. Mr. Mbeki’s mother was told he collapsed at work.',
  },
];
