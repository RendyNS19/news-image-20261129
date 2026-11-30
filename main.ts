// The Daily Ledger — news-image-20261129 entry (Node 22, standard library only).
// The program copies the entry.png beside this file to the output directory.
// The gate takes a whole PNG or JPEG of at most 1 MiB and 1024 by 1024 pixels.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, statSync } from 'node:fs';
import { join } from 'node:path';

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const src = new URL('./entry.png', import.meta.url);
const size = statSync(src).size;
if (size > 1048576) {
  console.error(`entry.png is ${size} bytes, over the 1 MiB gate cap`);
  process.exit(1);
}
copyFileSync(src, join(outDir, 'entry.png'));
