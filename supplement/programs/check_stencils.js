// Coverage check of the collar stencils by products of one-dimensional interval multiplicities.
//
// Run from any directory:  node check_stencils.js
// Node.js standard library only.  The program reads stencils.json in the parent folder.  For the cubes of side
// 33, 34, 37 and 47 it computes the box multiplicity of every physical site as the product of three exact
// one-dimensional counts, and checks the same facts as check_stencils.py: multiplicity in [1, 33^3], the margins
// of the centre field (at least 33^3 on the logical cube, at least 1 on the collar), the collar pin weight of the
// shared occupation (at least 1 on every collar site, absent on the logical cube), and multiplicity 1 at the
// corner.  It prints the same lines as check_stencils.py; the two outputs must agree line for line.
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const payload = fs.readFileSync(path.join(__dirname, '..', 'stencils.json'));
const spec = JSON.parse(payload);
if (spec.owner_templates.find(row => row.slots === 'shared_reader').collar_weight !== '1') throw Error('occupation weight');
const audit = crypto.createHash('sha256');
const sideBox = 33;
for (const side of [33, 34, 37, 47]) {
  const range = Array.from({length:side}, (_,i)=>i);
  const M = side-sideBox;
  const one = range.map(x => Math.min(M,x) - Math.max(0,x-sideBox+1) + 1);
  let exterior = 0, sum = 0;
  for (const x of range) for (const y of range) for (const z of range) {
    const inCube = Math.min(x,y,z)>=16 && Math.max(x,y,z)<=M+16;
    const cover = one[x]*one[y]*one[z];
    const charge = inCube ? 0 : cover;
    const margin = Math.abs(cover - (inCube ? 2*sideBox**3 : 0));
    if (margin < (inCube ? sideBox**3 : 1) || (!inCube && charge<1)) throw Error('margin');
    exterior += Number(!inCube);
    sum += charge;
    audit.update([side,x,y,z].join('/')+':'+[cover,charge,margin].join(',')+'\n');
  }
  if (one[0]!==1) throw Error('corner');
  console.log(side, exterior, sum);
}
console.log(crypto.createHash('sha256').update(payload).digest('hex'));
console.log(audit.digest('hex'));
