// Lists the photographs present, so that a document shows only those that exist.
import { readdirSync, writeFileSync } from 'node:fs';

const names = readdirSync(new URL('../public/assets/exhibits/', import.meta.url)).filter((f) => f.endsWith('.jpg')).sort();
writeFileSync(new URL('../src/data/photoList.json', import.meta.url), `${JSON.stringify(names, null, 2)}\n`);
console.log(`${names.length} photographs listed`);
