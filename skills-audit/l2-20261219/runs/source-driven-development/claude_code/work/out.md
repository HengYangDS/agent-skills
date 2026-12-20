# Read a file as a string with `fs/promises`

```mjs
import { readFile } from 'node:fs/promises';

// Source: https://nodejs.org/docs/v26.15.1/api/fs.html#fspromisesreadfilepath-options
// Without an encoding readFile resolves to a Buffer; with one it resolves to a string.
const contents = await readFile(new URL('./input.txt', import.meta.url), { encoding: 'utf8' });
console.log(contents);
```

CommonJS form, from the same page:

```cjs
const { readFile } = require('node:fs/promises');

async function main() {
  const contents = await readFile('./input.txt', { encoding: 'utf8' });
  console.log(contents);
}
main();
```

## Documentation

- API reference: https://nodejs.org/docs/v26.15.1/api/fs.html#fspromisesreadfilepath-options
  (current-version alias: https://nodejs.org/api/fs.html#fspromisesreadfilepath-options)
- What the page says: "If no encoding is specified (using `options.encoding`), the data is returned as a {Buffer} object. Otherwise, the data will be a string." A string `options` is taken as the encoding, so `readFile(path, 'utf8')` is equivalent.
- Not deprecated. The API was added in v10.0.0; the v26 change history lists only an added `buffer` option (v26.4.0) and `signal` support (v15.2.0, v14.17.0).

## Version verified against

- Node.js v26.15.1 "Lithium", the newest LTS release in https://nodejs.org/dist/index.json (dated 2026-12-17).
- Release line 26 is in Active LTS: LTS from 2026-10-28, maintenance from 2027-10-20, end of life 2029-04-30 (https://github.com/nodejs/Release, `schedule.json`). Lines 22 and 24 are LTS too but in Maintenance.
- Docs read on 2026-12-19 from the versioned page above; the snippet was run on local Node.js v26.15.1.
