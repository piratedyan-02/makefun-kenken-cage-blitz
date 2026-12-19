#!/usr/bin/env python3
"""KenKen Cage Blitz solver: cage-tuple enumeration + MRV backtracking.
Reads /input/<id>.in -> /output/<id>.out when mounted, else stdin -> stdout.
"""
import os, sys
from itertools import product

def cage_tuples(op, target, cells, n):
    m = len(cells)
    out = []
    for tup in product(range(1, n + 1), repeat=m):
        ok = True
        for i in range(m):
            for j in range(i):
                if (cells[i][0] == cells[j][0] or cells[i][1] == cells[j][1]) and tup[i] == tup[j]:
                    ok = False; break
            if not ok: break
        if not ok: continue
        if op == '=':
            good = tup[0] == target
        elif op == '+':
            good = sum(tup) == target
        elif op == '*':
            p = 1
            for v in tup: p *= v
            good = p == target
        elif op == '-':
            good = abs(tup[0] - tup[1]) == target
        else:  # '/'
            a, b = tup
            good = (a == target * b) or (b == target * a)
        if good: out.append(tup)
    return out

def solve_one(n, cages):
    cage_of = {}
    tuples = []
    for ci, (op, target, cells) in enumerate(cages):
        tuples.append(cage_tuples(op, target, cells, n))
        for cell in cells: cage_of[cell] = ci
    grid = [[0] * n for _ in range(n)]
    row_mask = [0] * n; col_mask = [0] * n
    cells_all = [(r, c) for r in range(n) for c in range(n)]
    def candidates(r, c):
        ci = cage_of[(r, c)]; cells = cages[ci][2]; idx = cells.index((r, c))
        vals = set()
        for tup in tuples[ci]:
            if all(grid[rr][cc] in (0, tup[k]) for k, (rr, cc) in enumerate(cells)):
                v = tup[idx]
                if not (row_mask[r] >> v) & 1 and not (col_mask[c] >> v) & 1:
                    vals.add(v)
        return vals
    def bt(filled):
        if filled == n * n: return True
        best = None; best_vals = None
        for r, c in cells_all:
            if grid[r][c] == 0:
                vals = candidates(r, c)
                if not vals: return False
                if best_vals is None or len(vals) < len(best_vals):
                    best = (r, c); best_vals = vals
                    if len(vals) == 1: break
        r, c = best
        for v in sorted(best_vals):
            grid[r][c] = v; row_mask[r] |= 1 << v; col_mask[c] |= 1 << v
            if bt(filled + 1): return True
            grid[r][c] = 0; row_mask[r] &= ~(1 << v); col_mask[c] &= ~(1 << v)
        return False
    bt(0)
    return ''.join(str(grid[r][c]) for r in range(n) for c in range(n))

def run(text):
    toks = text.replace('\n', ' \n ').split()
    # parse line-oriented: ops are tokens, numbers follow
    it = iter(text.split())
    try: t = int(next(it))
    except StopIteration: return ''
    out = []
    for _ in range(t):
        n = int(next(it)); k = int(next(it)); cages = []
        for _ in range(k):
            op = next(it); target = int(next(it)); m = int(next(it))
            cells = [(int(next(it)), int(next(it))) for _ in range(m)]
            cages.append((op, target, cells))
        out.append(solve_one(n, cages))
    return '\n'.join(out) + ('\n' if out else '')

def main():
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    files = []
    if os.path.isdir(in_dir):
        files = sorted(f for f in os.listdir(in_dir) if f.endswith('.in'))
    if files:
        os.makedirs(out_dir, exist_ok=True)
        for f in files:
            with open(os.path.join(in_dir, f)) as fh: data = fh.read()
            with open(os.path.join(out_dir, f[:-3] + '.out'), 'w') as fh: fh.write(run(data))
    else:
        sys.stdout.write(run(sys.stdin.read()))

if __name__ == '__main__':
    main()
