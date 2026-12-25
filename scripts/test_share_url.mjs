/**
 * Tests for the gallery Share button's link builder.
 *
 *   node scripts/test_share_url.mjs
 *
 * sharePath(spec, hash) maps the viewer's current route to the generated
 * share page `share/<project-slug>/<model-slug>.html` (scripts/
 * generate_share_pages.py) for the first model of the first non-empty pane,
 * appending the full hash when the view holds more than that one model so
 * the share page can forward it.
 *
 * sharePath is extracted straight out of index.html between the
 * __SHARE_URL_START__ / __SHARE_URL_END__ marker comments, so this tests
 * the shipped implementation rather than a copy of it. formatHash comes from
 * the __HASH_ROUTING__ block the same way, so the test feeds sharePath
 * exactly what the click handler does.
 */

import { fileURLToPath } from 'url';
import path from 'path';
import { readFileSync } from 'fs';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const html = readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');

function extract(name) {
  const start = `// __${name}_START__`;
  const end = `// __${name}_END__`;
  const i = html.indexOf(start);
  const j = html.indexOf(end);
  if (i === -1 || j === -1 || j < i) {
    throw new Error(`Could not find ${start} / ${end} markers in index.html`);
  }
  return html.slice(i + start.length, j);
}

const { sharePath, formatHash } = new Function(
  extract('SHARE_URL') + extract('HASH_ROUTING') + '; return { sharePath, formatHash };'
)();

let failures = 0;

function check(name, actual, expected) {
  const a = JSON.stringify(actual);
  const b = JSON.stringify(expected);
  if (a === b) {
    console.log(`  ok   ${name}`);
  } else {
    failures++;
    console.error(`  FAIL ${name}\n       expected: ${b}\n       actual:   ${a}`);
  }
}

function share(spec) {
  return sharePath(spec, formatHash(spec));
}

console.log('Single model shares its plain page');
check(
  'one pane, one model',
  share([[{ p: 'toothbrush', m: 'toothbrush-assembly' }]]),
  'share/toothbrush/toothbrush-assembly.html'
);

console.log('Multi-model views forward the full hash');
check(
  'one pane, two models',
  share([[{ p: 'toothbrush', m: 'backplate' }, { p: 'toothbrush', m: 'cup' }]]),
  'share/toothbrush/backplate.html#toothbrush/backplate,toothbrush/cup'
);
check(
  'two panes',
  share([[{ p: 'a', m: 'b' }], [{ p: 'c', m: 'd' }]]),
  'share/a/b.html#a/b+c/d'
);
check(
  'empty first pane previews the first loaded model',
  share([[], [{ p: 'vacuum-hose', m: 'adapter' }]]),
  'share/vacuum-hose/adapter.html'
);
check(
  'empty first pane with two loaded panes',
  share([[], [{ p: 'a', m: 'b' }], [{ p: 'c', m: 'd' }]]),
  'share/a/b.html#a/b+c/d'
);

console.log('Nothing loaded shares nothing');
check('no panes', share([]), null);
check('all panes empty', share([[], []]), null);
check('null spec', sharePath(null, ''), null);

if (failures) {
  console.error(`\n${failures} share-url assertion(s) failed`);
  process.exit(1);
}
console.log('\nAll share-url tests passed');
