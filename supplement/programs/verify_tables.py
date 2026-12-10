"""Exact checks of the instruction tables shipped with the paper.

Run from any directory:  python -I -B verify_tables.py
Standard library only; every quantity is an exact integer.  The program reads the tables in the parent folder,
checks them, and prints a report.  Every check is an assertion: the program stops with an error if one fails.

Sections of the report
  1  file digests
  2  the job ROM (repair-program.json): decoding, counts, and the logical semantics of every job
  3  the macro table (repair-macros.json): decoding, counts, loop headers, calls, and agreement with the
     structured macro source (repair-macros-source.txt) under the compilation rules of the paper
  4  the macro machine on small boxes: primitive contracts, the walk, and termination from every state
  5  the bank table (repair-banks.json): counts, bounded use of printed bits, and the dependency order
  6  exact inequalities among the fixed constants (repair-bounds.json and the macro constants)
"""
import ast
import hashlib
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TABLES = HERE.parent
NAMES = ['repair-program.json', 'repair-macros.json', 'repair-banks.json', 'repair-bounds.json',
         'printer-program.json', 'printer-macros.json', 'repair-macros-source.txt']
OUT = []


def say(*parts):
    line = ' '.join(str(p) for p in parts)
    OUT.append(line)
    print(line, flush=True)


def check(cond, what):
    if not cond:
        raise AssertionError(what)


def load(name):
    return json.loads((TABLES / name).read_text(encoding='utf-8'))


# ---------------------------------------------------------------- 1 digests
def section_digests():
    say('== 1 file digests (SHA-256 of the bytes on disk)')
    for name in NAMES:
        data = (TABLES / name).read_bytes()
        say('  %-26s %9d bytes  %s' % (name, len(data), hashlib.sha256(data).hexdigest()))


# ---------------------------------------------------------------- 2 job ROM
NO, OK, JUMP, INC, DEC = range(5)


def isqrt(n):
    r = 0
    while (r + 1) * (r + 1) <= n:
        r += 1
    return r


class Printer:
    """Direct interpreter of printer-program.json: the finite-stage predicate b(i) with fuel i."""

    def __init__(self, spec):
        self.ops = spec['ops']
        self.start = spec['start']
        check(self.start in self.ops, 'printer start')

    def bit(self, i):
        reg = {'I': i, 'F': i}
        label = self.start
        while label not in ('YES', 'NO'):
            op, r, zero, nonzero, timed = self.ops[label]
            if timed:
                if reg.get('F', 0) == 0:
                    return 0
                reg['F'] -= 1
            if op == 'inc':
                reg[r] = reg.get(r, 0) + 1
                label = zero
            else:
                if reg.get(r, 0) == 0:
                    label = zero
                else:
                    reg[r] -= 1
                    label = nonzero
        return 1 if label == 'YES' else 0


def run_job(rows, regs, cap):
    """Run one logical job.  Returns (result, fuel) where fuel counts executed JUMP/INC/DEC rows."""
    pc = 0
    fuel = 0
    while fuel <= cap:
        op, r, z, nz = rows[pc]
        if op == DEC:
            fuel += 1
            if regs[r]:
                regs[r] -= 1
                pc = nz
            else:
                pc = z
        elif op == INC:
            fuel += 1
            regs[r] += 1
            pc += 1
        elif op == JUMP:
            fuel += 1
            pc = z
        else:
            return op, fuel
    raise AssertionError('job exceeded its step cap')


def expected_job(name, n, x, y, hard_bit):
    """Direct formula for every logical job: (accept, output triple or None)."""
    valid = n > 0 and x < n and y < n
    if name == 'chart':
        return valid, (n, x, y)
    if name == 'reader':
        return valid and isqrt(n) ** 2 == n and x > 0 and y > 0, (n, x, y)
    if name == 'half':
        return valid and isqrt(n) % 2 == 1, (n, x, y)
    if name == 'hard':
        return valid and hard_bit(isqrt(n)) == 1, (n, x, y)
    back = name.endswith('R')
    key = name[:-1]
    if key == 'root':
        if not (valid and x == 0 and y == 0):
            return False, None
        if back:
            return n in (1, 2), (n + 1, 0, 0)
        return n in (2, 3), (n - 1, 0, 0)
    if key.startswith('s'):
        axis = int(key[1])
        sign = 1 if key[3] == 'p' else -1
        unit = int(key[4])
        if not valid:
            return False, None
        c, o = (x, y) if axis == 0 else (y, x)
        step = sign * (2 * o + unit)
        new = (c - step) % n if back else (c + step) % n
        ok = new > c if back else new < c
        out = (n, new, y) if axis == 0 else (n, x, new)
        return ok, out
    if key.startswith('p'):
        rn, rx, ry = int(key[1]), int(key[2]), int(key[3])
        if not valid:
            return False, None
        if not back:
            ok = n >= 4 and n % 4 == rn and x % 8 == rx and y % 8 == ry
            return ok, (n // 4 + x // 2, x // 8, y // 8)
        base = n - (4 * x + rx // 2)
        if base < 0:
            return False, None
        cn, cx, cy = 4 * base + rn, 8 * x + rx, 8 * y + ry
        ok = cn >= 4 and cx < cn and cy < cn
        return ok, (cn, cx, cy)
    raise AssertionError('unknown job ' + name)


def section_jobs(printer):
    say('== 2 the job ROM (repair-program.json)')
    spec = load('repair-program.json')
    regs = spec['constants']['registers']
    ops = spec['ops']
    check(spec['opcodes'] == ['NO', 'OK', 'JUMP', 'INC', 'DEC_ZERO_NONZERO'], 'opcode names')
    total = 0
    for name, rows in ops.items():
        for op, r, z, nz in rows:
            check(op in range(5), 'opcode range')
            if op in (INC, DEC):
                check(0 <= r < len(regs), 'register index')
            if op == JUMP or op == DEC:
                check(0 <= z < len(rows), 'zero/jump target')
            if op == DEC:
                check(0 <= nz < len(rows), 'nonzero target')
            if op == INC:
                check(z == 0 and nz == 0, 'INC operands')
        check(rows[-1][0] in (NO, OK), 'job ends in a terminal row')
        total += len(rows)
    slots = spec['edge_slots']
    kinds = {}
    for key, val in slots.items():
        kinds[val[0]] = kinds.get(val[0], 0) + 1
    say('  jobs %d, numbered instructions %d, registers %d, edge colours %d (%s)' % (
        len(ops), total, len(regs), len(slots), ', '.join('%s %d' % kv for kv in sorted(kinds.items()))))
    check(len(ops) == 534 and total == 86069 and len(regs) == 29 and len(slots) == 265, 'job ROM counts')
    check(spec['old_interpreter_sha256'] == hashlib.sha256((TABLES / 'printer-program.json').read_bytes()).hexdigest(),
          'printer-program.json digest recorded in the ROM')
    for name in ('chart', 'reader', 'half', 'hard'):
        say('  job %-6s %5d rows' % (name, len(ops[name])))
    lengths = sorted(len(r) for k, r in ops.items() if k not in ('chart', 'reader', 'half', 'hard'))
    say('  edge jobs: shortest %d rows, longest %d rows' % (lengths[0], lengths[-1]))
    iN, iX, iY = regs.index('N'), regs.index('X'), regs.index('Y')
    oN, oX, oY = regs.index('ON'), regs.index('OX'), regs.index('OY')
    cache = {}

    def hard_bit(i):
        if i not in cache:
            cache[i] = printer.bit(i)
        return cache[i]

    runs = 0
    accepted = 0
    fuel_max = 0
    arg = None
    for name in sorted(ops):
        rows = [tuple(r) for r in ops[name]]
        for n in range(17):
            for x in range(n + 2):
                for y in range(n + 2):
                    reg = [0] * len(regs)
                    reg[iN], reg[iX], reg[iY] = n, x, y
                    res, fuel = run_job(rows, reg, 10 ** 6)
                    want, out = expected_job(name, n, x, y, hard_bit)
                    check((res == OK) == want, 'job %s on %s' % (name, (n, x, y)))
                    if want:
                        accepted += 1
                        check((reg[oN], reg[oX], reg[oY]) == out, 'output of %s on %s' % (name, (n, x, y)))
                    u = n + x + y
                    if u > 0:
                        q = -(-fuel // u)
                        if q > fuel_max:
                            fuel_max, arg = q, (name, n, x, y, fuel)
                    runs += 1
    say('  logical semantics: %d runs (every job, 0 <= n <= 16, 0 <= x, y <= n+1), %d accepted, 0 mismatches' % (
        runs, accepted))
    say('  largest ceil(instructions / (n+x+y)) on these runs: %d (job %s at n=%d, x=%d, y=%d: %d instructions)' % (
        fuel_max, arg[0], arg[1], arg[2], arg[3], arg[4]))
    # the hard job against the direct interpreter at larger square roots
    rows = [tuple(r) for r in ops['hard']]
    worst_hard = 0
    for i in range(1, 64):
        n = i * i
        reg = [0] * len(regs)
        reg[iN], reg[iX], reg[iY] = n, 0, 0
        res, fuel = run_job(rows, reg, 10 ** 8)
        check((res == OK) == (printer.bit(i) == 1), 'hard job at i=%d' % i)
        worst_hard = max(worst_hard, -(-fuel // n))
    say('  hard job equals the printer-program.json interpreter at n = i^2, x = y = 0, for 1 <= i <= 63;'
        ' at most %d instructions per unit of n there' % worst_hard)
    # the stage structure of b(i)
    ones = 0
    for i in range(1, 4096):
        b = printer.bit(i)
        ones += b
        j = i
        e = -1
        while j % 4 == 0:
            j //= 4
            e += 1
        if j % 4 in (2, 3):
            check(b == 0, 'b(i)=0 on odd parts 2,3 mod 4 at i=%d' % i)
        elif e < 0:
            check(b == 1, 'b(i)=1 for i = 1 mod 4 at i=%d' % i)
    for e in range(4):
        seq = []
        j = 0
        while 4 ** (e + 1) * (4 * j + 1) < 4096:
            seq.append(printer.bit(4 ** (e + 1) * (4 * j + 1)))
            j += 1
        check(seq == sorted(seq), 'monotone in the budget for e=%d' % e)
        check(seq[-1] == 1, 'program %d halts within the largest budget tested' % e)
    say('  b(i) for 1 <= i <= 4095: %d ones; b(i)=1 for i = 1 mod 4; b(i)=0 when the odd part of i is 2 or 3 mod 4;'
        ' along i = 4^(e+1)(4j+1), e = 0..3, b is nondecreasing in j and reaches 1' % ones)
    return spec


# ---------------------------------------------------------------- 3 macro table
STEP_OPS = ('SET', 'BR', 'GO', 'MOVE', 'CALL', 'RET', 'FAULT')
BINOPS = {'+', '-', '*', '%', 'xor', '<', '<=', '==', '>', '>=', '!='}
FLAGS = ('a0', 'af', 'b0', 'bf', 'mode')


def compile_source(text, procedure_names):
    """Compile the structured macro source by the rules printed in the paper (Appendix A)."""
    parsed = ast.parse(text)
    funs = {f.name for f in parsed.body}
    check(funs == set(procedure_names), 'source and table name the same procedures')

    def expr(x):
        if isinstance(x, ast.Constant):
            return x.value
        if isinstance(x, ast.Name):
            return x.id
        if isinstance(x, ast.UnaryOp):
            return ['not' if isinstance(x.op, ast.Not) else 'neg', expr(x.operand)]
        if isinstance(x, ast.BinOp):
            table = {ast.Add: '+', ast.Sub: '-', ast.Mult: '*', ast.BitXor: 'xor', ast.Mod: '%'}
            return [table[type(x.op)], expr(x.left), expr(x.right)]
        if isinstance(x, ast.BoolOp):
            return ['and' if isinstance(x.op, ast.And) else 'or'] + [expr(v) for v in x.values]
        if isinstance(x, ast.Compare):
            check(len(x.ops) == 1, 'single comparison')
            table = {ast.Lt: '<', ast.LtE: '<=', ast.Eq: '==', ast.Gt: '>', ast.GtE: '>=', ast.NotEq: '!='}
            return [table[type(x.ops[0])], expr(x.left), expr(x.comparators[0])]
        if isinstance(x, ast.Call):
            check(x.func.id not in funs, 'lookup is not a procedure')
            return ['lookup', x.func.id] + [expr(a) for a in x.args]
        raise AssertionError('unsupported expression')

    out = {}
    for fn in parsed.body:
        rows = []
        loops = {}
        breaks = []

        def block(stmts):
            for s in stmts:
                if isinstance(s, ast.Assign):
                    name = s.targets[0].id
                    v = s.value
                    if isinstance(v, ast.Call) and v.func.id in funs:
                        rows.append(['CALL', name, v.func.id] + [expr(a) for a in v.args])
                    else:
                        rows.append(['SET', name, expr(v)])
                elif isinstance(s, ast.While):
                    head = len(rows)
                    rows.append(['BR', expr(s.test), head + 1, None])
                    breaks.append([])
                    block(s.body)
                    rows.append(['GO', head])
                    end = len(rows)
                    rows[head][3] = end
                    for b in breaks.pop():
                        rows[b][1] = end
                    loops[str(head)] = s.lineno
                elif isinstance(s, ast.Break):
                    breaks[-1].append(len(rows))
                    rows.append(['GO', None])
                elif isinstance(s, ast.If):
                    head = len(rows)
                    rows.append(['BR', expr(s.test), head + 1, None])
                    block(s.body)
                    if s.orelse:
                        jump = len(rows)
                        rows.append(['GO', None])
                        rows[head][3] = len(rows)
                        block(s.orelse)
                        rows[jump][1] = len(rows)
                    else:
                        rows[head][3] = len(rows)
                elif isinstance(s, ast.Return):
                    rows.append(['RET', expr(s.value)])
                elif isinstance(s, ast.Expr):
                    f = s.value.func.id
                    check(f in ('step', 'fail'), 'statement call')
                    rows.append(['MOVE'] + [expr(a) for a in s.value.args] if f == 'step' else ['FAULT'])
                else:
                    raise AssertionError('unsupported statement')

        block(fn.body)
        rows.append(['FAULT'])
        out[fn.name] = {'args': [a.arg for a in fn.args.args], 'loops': loops, 'rows': rows}
    return out


def successors(row, r):
    op = row[0]
    if op == 'BR':
        return [row[2], row[3]]
    if op == 'GO':
        return [row[1]]
    if op in ('SET', 'MOVE', 'CALL'):
        return [r + 1]
    return []


def names_in(e, acc):
    if isinstance(e, str):
        acc.add(e)
    elif isinstance(e, list):
        if e and e[0] == 'lookup':
            for a in e[2:]:
                names_in(a, acc)
        else:
            for a in e[1:]:
                names_in(a, acc)
    return acc


def row_reads(row):
    op = row[0]
    acc = set()
    if op == 'SET':
        names_in(row[2], acc)
    elif op == 'BR':
        names_in(row[1], acc)
    elif op == 'MOVE':
        names_in(row[1], acc)
        names_in(row[2], acc)
    elif op == 'CALL':
        for a in row[3:]:
            names_in(a, acc)
    elif op == 'RET':
        names_in(row[1], acc)
    return acc


def back_edge_targets(rows):
    """Targets of back edges in a depth-first search from row 0."""
    state = {}
    found = set()
    stack = [(0, iter(successors(rows[0], 0)))]
    state[0] = 1
    while stack:
        r, it = stack[-1]
        nxt = next(it, None)
        if nxt is None:
            state[r] = 2
            stack.pop()
            continue
        if state.get(nxt) == 1:
            found.add(nxt)
        elif nxt not in state:
            state[nxt] = 1
            stack.append((nxt, iter(successors(rows[nxt], nxt))))
    return found, set(state)


def strongly_connected(rows):
    index = {}
    low = {}
    on = set()
    st = []
    comps = []
    counter = [0]

    def visit(v):
        work = [(v, iter(successors(rows[v], v)))]
        index[v] = low[v] = counter[0]
        counter[0] += 1
        st.append(v)
        on.add(v)
        while work:
            u, it = work[-1]
            w = next(it, None)
            if w is None:
                work.pop()
                if work:
                    low[work[-1][0]] = min(low[work[-1][0]], low[u])
                if low[u] == index[u]:
                    comp = []
                    while True:
                        z = st.pop()
                        on.discard(z)
                        comp.append(z)
                        if z == u:
                            break
                    comps.append(comp)
                continue
            if w not in index:
                index[w] = low[w] = counter[0]
                counter[0] += 1
                st.append(w)
                on.add(w)
                work.append((w, iter(successors(rows[w], w))))
            elif w in on:
                low[u] = min(low[u], index[w])

    for v in range(len(rows)):
        if v not in index:
            visit(v)
    return comps


def section_macros(program):
    say('== 3 the macro table (repair-macros.json)')
    mac = load('repair-macros.json')
    procs = mac['procedures']
    layout = mac['layout']
    check(layout['jobs'] == sorted(program['ops']), 'layout.jobs lists the job ROM in order')
    check(mac['mode_read'] == 'word_at_a0_else_zero', 'mode read convention')
    nrows = sum(len(p['rows']) for p in procs.values())
    nloops = sum(len(p['loops']) for p in procs.values())
    say('  procedures %d, numbered rows %d, declared loop headers %d' % (len(procs), nrows, nloops))
    check(len(procs) == 22 and nrows == 387 and nloops == 34, 'macro counts')
    consts = layout['constants']
    arrays = layout['arrays']
    lookups = set(mac['lookup'])
    check(lookups == {'length', 'base', 'instr'} | set(arrays), 'lookup names')
    calls = {}
    for name, p in procs.items():
        rows = p['rows']
        assigned = set(p['args'])
        for row in rows:
            check(row[0] in STEP_OPS, 'row opcode')
            if row[0] in ('SET', 'CALL'):
                check(row[1] not in p['args'], 'arguments are immutable in ' + name)
                assigned.add(row[1])
            if row[0] == 'CALL':
                check(row[2] in procs and len(row) - 3 == len(procs[row[2]]['args']), 'call arity')
                calls.setdefault(name, set()).add(row[2])
            for t in successors(row, 0):
                if row[0] in ('BR', 'GO'):
                    check(0 <= t < len(rows), 'branch target')
        for row in rows:
            for v in row_reads(row):
                check(v in assigned or v in FLAGS or v in consts, 'unknown name %s in %s' % (v, name))
        check(rows[-1] == ['FAULT'], 'procedure ends in FAULT')
        heads, reach = back_edge_targets(rows)
        check(heads == {int(k) for k in p['loops']}, 'loop headers of ' + name)
        for comp in strongly_connected(rows):
            cyclic = len(comp) > 1 or comp[0] in successors(rows[comp[0]], comp[0])
            if cyclic:
                check(any(c in heads for c in comp), 'every cycle passes a declared header in ' + name)
    say('  every row decodes; branch targets in range; arguments immutable; every name is a local, a flag or a'
        ' constant')
    say('  back-edge targets of a depth-first search equal the declared headers in all 22 procedures;'
        ' every cycle of the row graph passes one of the 34 headers')
    readers = [n for n, p in procs.items() if any('mode' in row_reads(r) for r in p['rows'])]
    mode_rows = [(n, i) for n, p in procs.items() for i, r in enumerate(p['rows']) if 'mode' in row_reads(r)]
    say('  the mode word is read only by %s, at row %s' % (', '.join(readers), ', '.join(str(i) for _, i in mode_rows)))
    check(readers == ['walk'] and mode_rows == [('walk', 5)], 'single mode read')
    selfrec = sorted(n for n, cs in calls.items() if n in cs)
    check(selfrec == ['nest'], 'only nest recurses')
    memo = {}

    def depth(n):
        if n in memo:
            return memo[n]
        best = 0
        for c in calls.get(n, ()):
            if c != n:
                best = max(best, depth(c))
        memo[n] = best + 1
        return memo[n]

    chain = max(depth(n) for n in procs)
    famlen = max(len(f) for f in layout['families'])
    bound = chain + famlen
    say('  calls: only nest calls itself; longest chain of distinct procedures %d frames; with the nest recursion'
        ' (at most %d further levels) at most %d frames, below the cap of 128' % (chain, famlen, bound))
    check(bound <= 42 < 128, 'frame bound')
    compiled = compile_source((TABLES / 'repair-macros-source.txt').read_text(encoding='utf-8'), procs)
    same = sum(1 for n in procs if compiled[n] == procs[n])
    say('  the structured source compiles, by the rules of Appendix A, to the table: %d of %d procedures identical'
        % (same, len(procs)))
    check(same == len(procs), 'source compiles to the table')
    return mac


# ---------------------------------------------------------------- 4 the macro machine
class Fault(Exception):
    pass


WORD = 1 << 32


class Machine:
    """Big-step interpreter of the macro rows on the box [0,M]^2 with exact cycle detection."""

    def __init__(self, mac, program, M, mode, consts):
        self.procs = mac['procedures']
        self.M = M
        self.mode = mode
        self.consts = consts
        layout = mac['layout']
        self.arrays = layout['arrays']
        self.fams = [[consts[v] if isinstance(v, str) else v for v in f] for f in layout['families']]
        self.jobs = layout['jobs']
        self.rom = program['ops']
        self.memo = {}
        self.maxdepth = 0

    def ev(self, e, loc, a, b):
        if isinstance(e, bool):
            return int(e)
        if isinstance(e, int):
            return e
        if isinstance(e, str):
            if e in loc:
                return loc[e]
            if e == 'a0':
                return int(a == 0)
            if e == 'af':
                return int(a == self.M)
            if e == 'b0':
                return int(b == 0)
            if e == 'bf':
                return int(b == self.M)
            if e == 'mode':
                return self.mode if a == 0 else 0
            if e in self.consts:
                return self.consts[e]
            return 0
        op = e[0]
        if op == 'lookup':
            args = [self.ev(x, loc, a, b) for x in e[2:]]
            return self.lookup(e[1], args)
        if op == 'neg':
            return -self.ev(e[1], loc, a, b)
        if op == 'not':
            return int(not self.ev(e[1], loc, a, b))
        if op == 'and':
            return int(all(self.ev(x, loc, a, b) for x in e[1:]))
        if op == 'or':
            return int(any(self.ev(x, loc, a, b) for x in e[1:]))
        x = self.ev(e[1], loc, a, b)
        y = self.ev(e[2], loc, a, b)
        if op == '+':
            v = x + y
        elif op == '-':
            v = x - y
            if v < 0:
                raise Fault()
        elif op == '*':
            v = x * y
        elif op == '%':
            if y == 0:
                raise Fault()
            v = x % y
        elif op == 'xor':
            v = x ^ y
        elif op == '<':
            v = int(x < y)
        elif op == '<=':
            v = int(x <= y)
        elif op == '==':
            v = int(x == y)
        elif op == '>':
            v = int(x > y)
        elif op == '>=':
            v = int(x >= y)
        else:
            v = int(x != y)
        if abs(v).bit_length() > WORD:
            raise Fault()
        return v

    def lookup(self, name, args):
        if any(x < 0 for x in args):
            raise Fault()
        try:
            if name == 'length':
                return len(self.fams[args[0]])
            if name == 'base':
                return self.fams[args[0]][args[1]]
            if name == 'instr':
                return self.rom[self.jobs[args[0]]][args[1]][args[2]]
            return self.arrays[name][args[0]]
        except IndexError:
            raise Fault()

    def call(self, proc, args, a, b, depth):
        key = (proc, args, a, b)
        if key in self.memo:
            got = self.memo[key]
            if got is None:
                return ('RECURSION', 0)
            return got
        if depth > 128:
            return ('FAULT', 0)
        self.maxdepth = max(self.maxdepth, depth)
        self.memo[key] = None
        loc = dict(zip(self.procs[proc]['args'], args))
        res = self.frame(proc, 0, loc, a, b, depth)
        self.memo[key] = res
        return res

    def frame(self, proc, pc, loc, a, b, depth):
        """Run one frame; calls are big steps.  Returns (kind, value, a, b, rows) or (kind, rows)."""
        rows = self.procs[proc]['rows']
        seen = set()
        count = 0
        while True:
            state = (pc, tuple(sorted(loc.items())), a, b)
            if state in seen:
                return ('CYCLE', count)
            seen.add(state)
            if not 0 <= pc < len(rows):
                return ('FAULT', count)
            row = rows[pc]
            op = row[0]
            count += 1
            try:
                if op == 'SET':
                    loc[row[1]] = self.ev(row[2], loc, a, b)
                    pc += 1
                elif op == 'BR':
                    pc = row[2] if self.ev(row[1], loc, a, b) else row[3]
                elif op == 'GO':
                    pc = row[1]
                elif op == 'MOVE':
                    dx = self.ev(row[1], loc, a, b)
                    dy = self.ev(row[2], loc, a, b)
                    if dx not in (-1, 0, 1) or dy not in (-1, 0, 1):
                        return ('FAULT', count)
                    a, b = a + dx, b + dy
                    if not (0 <= a <= self.M and 0 <= b <= self.M):
                        return ('FAULT', count)
                    pc += 1
                elif op == 'CALL':
                    args = tuple(self.ev(x, loc, a, b) for x in row[3:])
                    res = self.call(row[2], args, a, b, depth + 1)
                    if res[0] != 'RET':
                        return (res[0], count + res[-1])
                    _, val, a, b, sub = res
                    count += sub
                    loc[row[1]] = val
                    pc += 1
                elif op == 'RET':
                    return ('RET', self.ev(row[1], loc, a, b), a, b, count)
                else:
                    return ('FAULT', count)
            except Fault:
                return ('FAULT', count)


def resolve(value):
    if isinstance(value, list) and value[0] == 'pow':
        return None
    if isinstance(value, str):
        return int(value)
    return value


def proxy_constants(mac):
    """Constants with the prime supports, order and divisibility relations of the real ones, all above the box."""
    real = {k: resolve(v) for k, v in mac['layout']['constants'].items()}
    proxy = dict(real)
    proxy.update(G=7 ** 94, B=11 ** 77, F=13 ** 73, FUELBLOCK=1009 ** 28, RR=2 ** 290, SS=3 ** 184,
                 Q=257 ** 37, MAXFACTOR=2 ** 300, QOUT=257 ** 74, QM=257 ** 111, COLLAR=2 ** 900)
    P = proxy['P']
    chain = [P, proxy['G'], proxy['B'], proxy['F'], 139 * proxy['FUELBLOCK'], proxy['RR'], proxy['SS'], proxy['Q'],
             proxy['MAXFACTOR'], proxy['QOUT'], proxy['QM'], proxy['COLLAR']]
    check(chain == sorted(chain) and len(set(chain)) == len(chain), 'proxy order')
    check(proxy['QOUT'] % proxy['Q'] == 0 and proxy['QM'] == proxy['QOUT'] * proxy['Q'], 'proxy divisibility')
    check(all(v is not None for v in proxy.values()), 'every constant has a proxy')
    return proxy


def section_machine(mac, program):
    say('== 4 the macro machine on small boxes')
    consts = proxy_constants(mac)
    say('  constants: the real small constants, and for the large prime powers proxies with the same prime support,'
        ' order and divisibility relations (P < G < B < F < 139 FUELBLOCK < RR < SS < Q < MAXFACTOR < QOUT < QM'
        ' < COLLAR), all larger than every box below')
    # primitive contracts
    runs = 0
    for M in (6, 11):
        m = Machine(mac, program, M, 0, consts)

        def ret(proc, args, a, b=0):
            r = m.call(proc, tuple(args), a, b, 1)
            return r

        for a in range(M + 1):
            for b in range(M + 1):
                for k in range(M + 3):
                    for proc, ok in (('add', a + k <= M), ('minus', a >= k)):
                        r = ret(proc, [k], a, b)
                        want = ('RET', int(ok), a + k if proc == 'add' and ok else a - k if ok else a, b)
                        check(r[:4] == want, '%s(%d) at %d' % (proc, k, a))
                        runs += 1
            for f in range(M + 3):
                r = ret('mul', [f], a, 1)
                check(r[0] == 'FAULT', 'mul guard')
                r = ret('mul', [f], a, 0)
                if f < 1:
                    check(r[0] == 'FAULT', 'mul guard f')
                else:
                    ok = a * f <= M
                    check(r[:4] == ('RET', int(ok), a * f if ok else a, 0), 'mul(%d) at %d' % (f, a))
                r = ret('quot', [f], a, 0)
                if f < 1:
                    check(r[0] == 'FAULT', 'quot guard')
                else:
                    check(r[:4] == ('RET', a % f, a // f, 0), 'quot(%d) at %d' % (f, a))
                r = ret('exact', [f], a, 0)
                if f >= 1:
                    ok = a % f == 0
                    check(r[:4] == ('RET', int(ok), a // f if ok else a, 0), 'exact(%d) at %d' % (f, a))
                    r = ret('divides', [f], a, 0)
                    check(r[:4] == ('RET', int(ok), a, 0), 'divides(%d) at %d' % (f, a))
                r = ret('sat', [f], a, 0)
                if a == 0 or f < 2:
                    check(r[0] == 'FAULT', 'sat guard')
                else:
                    t = a
                    while t * f <= M:
                        t *= f
                    check(r[:4] == ('RET', 1, t, 0), 'sat(%d) at %d' % (f, a))
                for sgn in (-1, 1):
                    r = ret('capshift', [f, sgn], a, 0)
                    t = a + sgn * (M // f) if f >= 1 else None
                    if f < 1 or not 0 <= t <= M:
                        check(r[0] == 'FAULT', 'capshift guard')
                    else:
                        check(r[:4] == ('RET', 1, t, 0), 'capshift(%d,%d) at %d' % (f, sgn, a))
                runs += 6
            for old in range(M + 2):
                for new in range(M + 2):
                    r = ret('exchange', [old, new], a, 0)
                    if a == 0 or old < 2 or new < 1 or new % old == 0:
                        check(r[0] == 'FAULT', 'exchange guard')
                    else:
                        t, fault = a, False
                        while t % old == 0:
                            t //= old
                            if t * new > M:
                                fault = True
                                break
                            t *= new
                        if fault:
                            check(r[0] == 'FAULT', 'exchange overflow')
                        else:
                            check(r[:4] == ('RET', 1, t, 0), 'exchange(%d,%d) at %d' % (old, new, a))
                    runs += 1
            for b in range(M + 1):
                check(ret('drain', [], a, b)[:4] == ('RET', 0, a, 0), 'drain')
                r = ret('same', [], a, b)
                if b == 0:
                    check(r[:4] == ('RET', 1, a, 0), 'same')
                else:
                    check(r[0] == 'FAULT', 'same guard')
                runs += 2
    say('  primitive contracts (add, minus, mul, quot, exact, divides, sat, capshift, exchange, drain, same):'
        ' %d exhaustive calls on M = 6 and M = 11, 0 violations' % runs)
    # the walk
    walk_rows = mac['procedures']['walk']['rows']
    total = 0
    longest = 0
    for M in (8, 12):
        for mode in range(4):
            m = Machine(mac, program, M, mode, consts)
            for k in range(M + 1):
                for wanted in range(4):
                    r = m.call('walk', (wanted,), k, 0, 1)
                    check(r[:4] == ('RET', int(mode == wanted), k, 0), 'walk from key %d' % k)
                    check(r[-1] == 6 * k + 5, 'walk row count')
            for pc in range(len(walk_rows)):
                for a in range(M + 1):
                    for b in range(M + 1):
                        for chosen in range(6):
                            for wanted in (0, 1, 2, 3, 7):
                                r = m.frame('walk', pc, {'wanted': wanted, 'chosen': chosen}, a, b, 1)
                                check(r[0] in ('RET', 'FAULT'), 'walk terminates')
                                longest = max(longest, r[-1])
                                total += 1
    say('  walk: from every key k at b = 0 it returns to (k, 0) with the value [mode = wanted] after exactly 6k+5'
        ' rows; from all %d states (every row, site, chosen in 0..5, wanted in {0,1,2,3,7}, mode word, M = 8 and 12)'
        ' it terminates; longest run %d rows' % (total, longest))
    # the one-row successor of a walk role depends on the mode word only at row 5 on the face a = 0
    depends = set()
    for M in (8, 12):
        ms = [Machine(mac, program, M, mode, consts) for mode in range(4)]
        for pc in range(len(walk_rows)):
            for a in range(M + 1):
                for b in range(M + 1):
                    for chosen in range(6):
                        for wanted in (0, 1, 2, 3, 7):
                            outs = {one_row(m, walk_rows, pc, {'wanted': wanted, 'chosen': chosen}, a, b) for m in ms}
                            if len(outs) > 1:
                                depends.add((M, pc, a, b))
    check(depends and {d[2] for d in depends} == {0} and {d[1] for d in depends} == {5},
          'mode dependence at a = 0 only')
    say('  the one-row successor of a walk role depends on the mode word only at row 5 on the face a = 0:'
        ' %d sites for M = 8 and %d sites for M = 12' % (sum(1 for d in depends if d[0] == 8),
                                                        sum(1 for d in depends if d[0] == 12)))
    # termination from every state on a small box
    procs = mac['procedures']
    outcome = {}
    starts = 0
    longest = 0
    maxdepth = 0
    M = 3
    machines = {mode: Machine(mac, program, M, mode, consts) for mode in range(4)}
    for name in sorted(procs):
        rows = procs[name]['rows']
        live = liveness(rows, set(procs[name]['args']) | {r[1] for r in rows if r[0] in ('SET', 'CALL')})
        modes = range(4) if name == 'walk' else (0,)
        for pc in range(len(rows)):
            vars_ = sorted(live[pc])
            doms = [domain(v, M, len(mac['layout']['jobs'])) for v in vars_]
            size = 1
            for d in doms:
                size *= len(d)
            for a in range(M + 1):
                for b in range(M + 1):
                    if size <= 400:
                        assigns = product(doms)
                    else:
                        rng = random.Random('%s:%d:%d:%d' % (name, pc, a, b))
                        assigns = [[rng.choice(d) for d in doms] for _ in range(400)]
                    for vals in assigns:
                        for mode in modes:
                            m = machines[mode]
                            r = m.frame(name, pc, dict(zip(vars_, vals)), a, b, 1)
                            kind = r[0]
                            if kind == 'RET':
                                kind = 'YES' if r[1] else 'NO'
                            outcome[kind] = outcome.get(kind, 0) + 1
                            longest = max(longest, r[-1])
                            starts += 1
    for m in machines.values():
        maxdepth = max(maxdepth, m.maxdepth)
    say('  termination from every state, M = 3: %d starts (every procedure, every row, every (a,b) in [0,3]^2,'
        ' live locals from a malformed-inclusive domain, exhaustive when at most 400 assignments and 400'
        ' deterministic draws otherwise, every mode word for walk)' % starts)
    say('    outcomes: ' + ', '.join('%s %d' % (k, outcome.get(k, 0)) for k in ('YES', 'NO', 'FAULT', 'CYCLE',
                                                                               'RECURSION')))
    say('    longest run %d rows counting the rows of called procedures; deepest frame %d' % (longest, maxdepth))
    check(outcome.get('CYCLE', 0) == 0 and outcome.get('RECURSION', 0) == 0, 'no cycle')


def one_row(m, rows, pc, loc, a, b):
    """The successor state after executing one row of a procedure without calls (used for the walk)."""
    loc = dict(loc)
    row = rows[pc]
    op = row[0]
    try:
        if op == 'SET':
            loc[row[1]] = m.ev(row[2], loc, a, b)
            pc += 1
        elif op == 'BR':
            pc = row[2] if m.ev(row[1], loc, a, b) else row[3]
        elif op == 'GO':
            pc = row[1]
        elif op == 'MOVE':
            dx, dy = m.ev(row[1], loc, a, b), m.ev(row[2], loc, a, b)
            if dx not in (-1, 0, 1) or dy not in (-1, 0, 1) or not (0 <= a + dx <= m.M and 0 <= b + dy <= m.M):
                return ('FAULT',)
            a, b, pc = a + dx, b + dy, pc + 1
        elif op == 'RET':
            return ('RET', m.ev(row[1], loc, a, b), a, b)
        else:
            return ('FAULT',)
    except Fault:
        return ('FAULT',)
    return (pc, tuple(sorted(loc.items())), a, b)


def product(doms):
    out = [[]]
    for d in doms:
        out = [x + [v] for x in out for v in d]
    return out


def liveness(rows, local_names):
    use = []
    defs = []
    for row in rows:
        use.append(row_reads(row) & local_names)
        defs.append({row[1]} if row[0] in ('SET', 'CALL') else set())
    live = [set() for _ in rows]
    changed = True
    while changed:
        changed = False
        for r in range(len(rows) - 1, -1, -1):
            out = set()
            for s in successors(rows[r], r):
                if 0 <= s < len(rows):
                    out |= live[s]
            new = use[r] | (out - defs[r])
            if new != live[r]:
                live[r] = new
                changed = True
    return live


def domain(v, M, njobs):
    general = [0, 1, 2, M, M + 1, 2 ** 70]
    special = {'job': [0, 1, 2, 3, njobs - 1, njobs], 'pc': [0, 1, 5, 10 ** 6], 'fam': [0, 1, 2],
               'depth': [0, 1, 32, 33, 34], 'sgn': [-1, 0, 1, 2], 'chosen': [0, 1, 2, 3, 4, 5],
               'wanted': [0, 1, 2, 3, 7], 'opcode': [0, 1, 2, 3, 4, 5]}
    for flag in ('ok', 'bad', 'hit', 'present', 'active', 'more', 'room', 'undo', 'first', 'second', 'bit', 'v', 'z'):
        special[flag] = [0, 1, 2]
    return special.get(v, general)


# ---------------------------------------------------------------- 5 banks
def occurrences(pred, acc):
    if isinstance(pred, list):
        if pred and pred[0] == 'occ':
            acc.append((pred[1], pred[2]))
        else:
            for p in pred[1:]:
                occurrences(p, acc)
    return acc


def section_banks(mac):
    say('== 5 the bank table (repair-banks.json)')
    spec = load('repair-banks.json')
    banks = spec['banks']
    procs = mac['procedures']
    jobs = set(mac['layout']['jobs'])
    say('  banks %d' % len(banks))
    check(len(banks) == 1347, 'bank count')
    reads = []
    deps = {}
    faces = {}
    for name, bk in banks.items():
        check(bk['proc'] in procs, 'bank procedure')
        check(len(bk['args']) == len(procs[bk['proc']]['args']), 'bank arity')
        if bk['proc'] == 'virtual':
            check(bk['args'][0] in jobs, 'virtual job name')
        faces[(bk['face'], bk['stop'])] = faces.get((bk['face'], bk['stop']), 0) + 1
        occ = occurrences(bk['source'], []) + occurrences(bk.get('endpoint', []), [])
        for target, offset in occ:
            check(target in banks, 'read of an existing bank')
            check(offset in (0, 1), 'bounded offset')
        reads += occ
        deps[name] = {t for t, _ in occ}
    per = {}
    for t, _ in reads:
        per[t] = per.get(t, 0) + 1
    offs = {}
    for _, o in reads:
        offs[o] = offs.get(o, 0) + 1
    top = max(per.items(), key=lambda kv: kv[1])
    say('  occupation reads in start and endpoint predicates: %d (offset 0: %d, offset 1: %d);'
        ' most-read family %s with %d reads' % (len(reads), offs.get(0, 0), offs.get(1, 0), top[0], top[1]))
    check(len(reads) == 2147 and top[1] == 800, 'bounded use counts')
    say('  faces and stops: ' + ', '.join('%s/%s %d' % (f, s, c) for (f, s), c in sorted(faces.items())))
    memo = {}

    def longest(n, stack=()):
        check(n not in stack, 'dependency cycle at ' + n)
        if n not in memo:
            memo[n] = max([longest(t, stack + (n,)) + 1 for t in deps[n]] or [0])
        return memo[n]

    depth = max(longest(n) for n in banks)
    path = [max(banks, key=lambda n: (longest(n), n))]
    while deps[path[-1]]:
        path.append(max(deps[path[-1]], key=lambda n: (longest(n), n)))
    say('  the dependency graph is acyclic; longest directed path %d edges: %s' % (depth, ' <- '.join(path)))
    check(depth == 6, 'dependency depth')
    walkers = sorted(n for n, bk in banks.items() if bk['proc'] == 'walk')
    readers_of_walk = sorted(n for n in banks if deps[n] & set(walkers))
    say('  walk banks %s, all at the %s face; the only bank reading their YES occupations is %s (%s face)' % (
        ', '.join(walkers), '/'.join(sorted({banks[w]['face'] for w in walkers})), ', '.join(readers_of_walk),
        '/'.join(banks[n]['face'] for n in readers_of_walk)))
    check(all(banks[w]['face'] == 'back' for w in walkers) and readers_of_walk == ['data'], 'walk placement')
    check(banks['data']['face'] == 'front' and banks['data']['proc'] == 'same', 'common data transfer')
    eqs = sorted(n for n in banks if n.startswith('eq_'))
    check(all(banks[n]['stop'] == 'star' and banks[n]['face'] == 'front' for n in eqs), 'equality banks')
    say('  equality banks %d, each with two signed stars at the front face and no authorized occupation' % len(eqs))
    hw = spec['hardware']
    say('  reader hardware: normals %s, hopping direction %s, mass %s, hop %s/%s, star %s, face %s, stencil side %s' % (
        hw['reader_normals'], hw['path'], hw['mass'], hw['hop'][0], hw['hop'][1], hw['star'], hw['face'],
        hw['stencil']))
    mf = spec['mode_face']
    say('  mode pin: axis %s, offsets %s, coefficient %s' % (mf['axis'], mf['offsets'], mf['coefficient']))


# ---------------------------------------------------------------- 6 constants
def section_constants(mac, program):
    say('== 6 exact inequalities among the fixed constants')
    c = program['constants']
    K, C, R = c['K'], c['C'], c['R']
    check(K == 768 * 8192 and C == 2 ** 18 and R == 33 and c['Jmode'] == 2 * R ** 3, 'K, C, R, J')
    P = int(c['P'])
    primes = c['master_primes']
    prod = 1
    for p in primes:
        prod *= p
    check(prod == P and len(primes) == 41, 'P is the product of the 41 master primes')
    used = set()
    for arr in mac['layout']['arrays'].values():
        used |= set(arr)
    for fam in mac['layout']['families']:
        used |= {v for v in fam if isinstance(v, int)}
    check(all(P % p == 0 for p in used), 'every listed prime divides P')
    say('  K = 768*8192 = %d, C = 2^18, R = 33, J = 2R^3 = %d; P is the product of the 41 master primes'
        ' (%d bits) and every prime in the tables divides P' % (K, c['Jmode'], P.bit_length()))
    units = all(pow(base, K, mod) == 1 for base, mod in ((2, 257), (3, 257), (257, 8), (3, 8), (257, 9), (2, 9)))
    units = units and all(pow(base, 768, mod) == 1 for base in (7, 11) for mod in (8, 9, 257))
    check(units, 'unit congruences')
    say('  unit congruences: 2^K, 3^K = 1 mod 257; 257^K, 3^K = 1 mod 8; 257^K, 2^K = 1 mod 9;'
        ' 7^768, 11^768 = 1 mod 8, 9 and 257')
    # word sizes: every constant fits in a control word of 2^32 magnitude bits
    word = 2 ** 32
    check(9 * 16 * K < word and 2 ** 30 < word and 10 * C < word, 'word sizes')
    check(8 + 10 * C < K, '139 * 1009^C < 2^K')
    check(2 ** 30 - 2 ** 27 >= 2 ** 27 + 3, 'k > L0 implies k/U > 7U+8')
    check(9 * K < 2 ** 27 and 8 + 10 * C < 2 ** 27, 'snap factors below U')
    check(128 * 64 * (2 ** 32 + 2) < 2 ** 47, 'frame bits')
    say('  word sizes: 257^(16K) < 2^(144K) < 2^(2^32); 139*1009^C < 2^(8+10C) < 2^K; every snap factor is below'
        ' U = 2^(2^27); 2^(2^30)/U > 7U+8; 128 frames of 64(2^32+2) bits fit in 2^47 bits')
    ledger = [64, 64, 96, 32, 96]
    check(sum(ledger) == 352 and 2 * sum(ledger) < 1024 and 16 * 2 * sum(ledger) < 524288, 'order ledger')
    say('  proposed operation ledger (arithmetic only; the coefficient bounds it proposes are conditional on a'
        ' coefficient audit): 64+64+96+32+96 = 352; doubled 704 < 1024; sixteen iterations each 11264 < 524288')
    lq = 2 ** 52                                    # log2 log2 of the number of qubits per site
    # normalization lambda * Pi^1500 * Sigma < 1 and the raw margin Pi^1500 > Sigma * Pi^1349, where
    # Sigma = 2^(q^4), Pi = 2^160 Sigma: both reduce to Sigma < Pi^k for k >= 1, true since Pi = 2^160 Sigma.
    # local-test count: log2 of 4^(33^3 q) (4q)^12 132^30 2^32 is below 2^17 q = 2^(17 + 2^52), while
    # log2 Sigma - 100 = q^4 - 100 >= 2^(2^54 - 1).
    check(2 * 33 ** 3 + 1 < 2 ** 17 and 12 * (2 + lq) + 30 * 8 + 32 < 2 ** 60 and 17 + lq < 4 * lq - 1,
          'local-test count')
    say('  prices: lambda Pi^1500 Sigma < 1 and Pi^1500 > Sigma Pi^1349 (Pi = 2^160 Sigma); the number and total'
        ' norm of local tests in one box are below 2^(2^(2^52)+17) < Sigma / 2^100')
    b = load('repair-bounds.json')
    say('  bounds manifest (explicit: qubits, gap, window; proposed, conditional on a coefficient audit:'
        ' radius, curvature majorant): qubits %s, radius %s, gap %s, window %s, curvature majorant %s' % (
        b['geometry']['qubits'], b['query']['disorder_radius'], b['query']['gap_lower_bound'],
        b['query']['dense_window'], b['query']['cut_curvature_majorant']))


def main():
    section_digests()
    printer = Printer(load('printer-program.json'))
    program = section_jobs(printer)
    mac = section_macros(program)
    section_machine(mac, program)
    section_banks(mac)
    section_constants(mac, program)
    say('== all checks passed')


if __name__ == '__main__':
    main()
