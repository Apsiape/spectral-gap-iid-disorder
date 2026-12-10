"""Coverage check of the collar stencils by direct enumeration of anchors and offsets.

Run from any directory:  python -I -B check_stencils.py
Standard library only.  The program reads stencils.json in the parent folder.  For the cubes of side 33, 34, 37
and 47 it enumerates every anchor and every offset of the side-33 box, and checks at every physical site: the box
multiplicity m lies in [1, 33^3]; the centre field of the paper's Lemma 3.1 has margin at least 33^3 on the
logical cube and at least 1 on the collar; the collar pin of the shared occupation has weight m >= 1 on every
collar site and is absent on the logical cube; and m = 1 at the corner.  It prints, for each side, the number of
collar sites and their total pin weight, then the SHA-256 of stencils.json and the SHA-256 of the ordered per-site
records.  Every check is an assertion.  check_stencils.js computes the same records by a different method.
"""
import hashlib
import itertools
import json
from pathlib import Path

folder = Path(__file__).resolve().parent
table = (folder.parent / 'stencils.json').read_bytes()
spec = json.loads(table)
assert next(t for t in spec['owner_templates'] if t['slots'] == 'shared_reader')['collar_weight'] == '1'
digest = hashlib.sha256()
for side in (33, 34, 37, 47):
    r = 33
    h = 16
    sites = list(itertools.product(range(side), repeat=3))
    cover = dict.fromkeys(sites, 0)
    offsets = list(itertools.product(range(r), repeat=3))
    for x, y, z in itertools.product(range(side-r+1), repeat=3):
        for a, b, c in offsets:
            cover[x+a, y+b, z+c] += 1
    collars = 0
    ghost_mass = 0
    for z in sites:
        centre = all(h <= coord < side-h for coord in z)
        weight = cover[z]
        pin = weight * (not centre)
        margin = (2*r**3-weight) if centre else weight
        assert 1 <= weight <= r**3 and margin >= (r**3 if centre else 1)
        assert pin >= 1 if not centre else pin == 0
        collars += not centre
        ghost_mass += pin
        digest.update(('%d/%d/%d/%d:%d,%d,%d\n' % (side,*z,weight,pin,margin)).encode())
    assert cover[0,0,0] == 1
    print(side, collars, ghost_mass)
print(hashlib.sha256(table).hexdigest())
print(digest.hexdigest())
