# Read a file as a UTF-8 string

Verified on Node.js v26.15.1 (latest LTS on 2026-12-19). [Official `fsPromises.readFile()` documentation](https://nodejs.org/download/release/v26.15.1/docs/api/fs.html#fspromisesreadfilepath-options)

Run this ES module from the directory containing `out.md`. Passing `'utf8'` gives you a string instead of a `Buffer`.

```js
import { readFile } from 'node:fs/promises';

const text = await readFile('./out.md', 'utf8');
```
