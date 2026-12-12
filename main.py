import os


def solve(rows, C):
    # Flat grid, width W = C + 1: each row followed by one wall cell, which
    # also serves as the left wall of the next row. A wall row above and below.
    W = C + 1
    g = bytearray(b'#' * W + b'#'.join(rows) + b'#' * (W + 1))
    s = g.find(b'S')
    e = g.find(b'E')
    g[s] = 35
    frontier = [s]
    d = 0
    while frontier:
        d += 1
        nxt = []
        for p in frontier:
            for q in (p - 1, p + 1, p - W, p + W):
                if g[q] != 35:
                    if q == e:
                        return d
                    g[q] = 35
                    nxt.append(q)
        frontier = nxt
    return -1


def main():
    ind = os.environ.get('MAKEFUN_INPUT_DIR') or '/input'
    outd = os.environ.get('MAKEFUN_OUTPUT_DIR') or '/output'
    name = [n for n in os.listdir(ind) if n.endswith('.in')][0]
    with open(os.path.join(ind, name), 'rb') as f:
        lines = f.read().split(b'\n')
    t = int(lines[0])
    i = 1
    out = []
    for _ in range(t):
        r, c = lines[i].split()
        r = int(r)
        out.append(solve(lines[i + 1:i + 1 + r], int(c)))
        i += 1 + r
    with open(os.path.join(outd, name[:-3] + '.out'), 'w') as f:
        f.write('\n'.join(map(str, out)) + '\n')


main()
