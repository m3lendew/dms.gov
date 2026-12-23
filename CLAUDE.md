# Archive of the U.S. Department of Metaphysical Sciences

A fan-made horror website set in the lore of the Wifies Minecraft ARG. It poses as a FOIA reading room: a court has ordered a fictional department to release its files. Vite, React and TypeScript, plain CSS, no server.

If `HANDOVER.md` exists, there is unfinished work: read it.

## Rules the user has set

- **Tone.** Dry, bureaucratic, formal, as if written by a committee. The horror is in what is stated plainly. No dramatic one-liners, no instructions to the reader such as "do not turn around", nothing that sounds like a creepypasta or an AI.
- **Fiction is stated once**, in the opening disclaimer. After it, nothing on the site admits to being a game: no puzzles, logins, effects menus or jokes.
- **Look.** A government website of about the year 2000. Effects are slow and slight.
- **Paper.** Every document is on A4 sheets. Text never runs past its sheet.
- **Dates.** A document is never dated before the events in it. Real public events are used accurately.
- **Pictures** must pass for real photographs of their year.
- All text is original. Do not copy from other works.

## Where things are

- `src/data/*.ts`: the documents. `src/data/unlistedRooms.ts` is the room survey, 1998 to 2005; its closing schedule must agree with each report.
- `src/lib/records.ts`: numbers all documents by date. Link by slug, never by DMS number, because numbers move when a document is added. `[[6|9]]` prints a black bar nine letters wide under exemption (b)(6).
- `src/data/paperMeta.ts`: letterheads, forms, photographs and captions. A photograph shows only if its file exists in `public/assets/exhibits`.
- `src/data/pageCounts.ts`: pages of text per document, measured from the finished sheets. Correct it when a text changes length, or page numbers will repeat.
- `tools/art`: draws the stamps, paper and hand-drawn plates. `tools/darkroom`: the Blender scenes.
- The wear on type and rubber stamps is a set of mask pictures (`toner`, `print`, `rubber` in `public/assets/paper/marks`, drawn by `marks.py grain`). Do not use live SVG filters for it: whole headings vanished.

## Commands

`npm run lint` checks types. `npm run build` lists the photographs and builds into `dist`. `npx vite preview` shows the result.

`node tools/check-documents.mjs measure`, with `npx vite preview --port 4194` running, opens every document in Edge and reports text past the sheet, broken pictures and repeated page numbers.

## Publishing

The site is https://m3lendew.github.io/dms.gov/, from the public repository `m3lendew/dms.gov`. Every push to `main` builds and publishes it within a few minutes (`.github/workflows/pages.yml`). Everything in the repository can be read by anyone.

## Photographs

Every photograph is a Blender scene (made with Blender 5.3.1; the path is in `tools/darkroom/render.bat`). To make one again at full size, in `tools/darkroom`: `blender -b --factory-startup -P scenes.py -- --samples 512 --only name`. Add `--out folder --scale 0.5 --samples 64` for a quick look that leaves the site alone.

- `scenes.py`, `liminal.py`, `rooms.py`: the scenes. `kit.py`: materials, props, people, bedding, grass. `develop.py`: the film or camera each picture was taken with. `prints.py`: drawn labels, made with ordinary Python because Blender's has no Pillow.
- `scans.py`: which Poly Haven scan lies on which material, how deep its relief is carved (`RELIEF`), and which floors are polished or wet (`GLOSS`). `HAZE` in `scenes.py` sets how thick the air is.
- `scanned/` and `people.blend` are not in the repository. `fetch_scans.py` fetches the scans again; `bake_people.py` makes the people.
- Every picture is already fully ray traced. What makes one look real is relief, dirt, reflections and uneven light, not more samples. Never hide a bad object or room under grain or blur.
- **People are the exception**, at the user's request: the figures cannot pass for real up close, so keep them in shadow, far off, out of focus or in outline (see `opening`, `doorway`, `cctv_corridor`). `shake` and `rough` in a scene's return value blur and roughen the exposure.
- Scanned plants keep their colour inside a node group; `_tinted` in `kit.py` handles this. Rotated objects need `bake_turns()` or their texture smears.
- Look at every picture after rendering it, and compare it with its caption in `src/data/paperMeta.ts`. If they disagree, change the picture.
