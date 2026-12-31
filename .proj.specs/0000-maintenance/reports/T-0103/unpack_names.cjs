// The rule of actions/download-artifact v8.0.2 (commit 9000827c, dist/index.js, lines 67464 and 67964) on hostile names.
const path = require('path').posix;
const names = ['../x', '../../x', 'a/../../x', '/../x', '/etc/x', '....//x', 'a/..', '..', './../x', 'a//..//..//x', '\\..\\x', '..\\..\\x', 'x-1.whl'];
let out = 0;
for (const name of names) {
  const cleaned = name.replace(/(?<=^|[/\\]+)[.][.]+(?=[/\\]+|$)/g, '.');
  const target = path.join('/work/dist', cleaned);
  const inside = target === '/work/dist' || target.startsWith('/work/dist/');
  if (!inside) out++;
  console.log(`${inside ? 'inside ' : 'OUTSIDE'} ${JSON.stringify(name)} -> ${target}; without the rule: ${path.join('/work/dist', name)}`);
}
console.log(`${out} of ${names.length} outside`);
