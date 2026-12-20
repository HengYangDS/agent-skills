# Read a file as a string with `node:fs/promises`

Verified against: Node.js 26.x (Lithium, current LTS line) — docs page labelled **Node.js v26.15.0 Documentation**; latest v26 release at check time was v26.15.1 (2026-12-17).

Docs: https://nodejs.org/docs/latest-v26.x/api/fs.html#fspromisesreadfilepath-options

Docs state: "If no encoding is specified (using `options.encoding`), the data is returned as a Buffer object. Otherwise, the data will be a string. If `options` is a string, then it specifies the encoding."

```js
import { readFile } from 'node:fs/promises';

try {
  const contents = await readFile('file.txt', { encoding: 'utf8' });
  console.log(contents);
} catch (err) {
  console.error(err.message);
}
```
