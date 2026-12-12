import os


def walk(g, W, s, e):
    # Junction-free maze: every component is a simple path or cycle. Follow
    # it from S one straight run at a time: a horizontal run ends at the next
    # 0 byte in g, a vertical one at the next 0 byte in T, the column-major
    # copy of g (each column starts and ends with a pad-row 0). On a cycle
    # the walk comes back to S, and E is the nearer way round.
    H = len(g) // W
    T = b''.join([g[c::W] for c in range(W)])
    er, ec = divmod(e, W)
    sr, sc = divmod(s, W)
    for d0 in (1, -1, W, -W):
        if not g[s + d0]:
            continue
        p = s
        dr = d0
        k = 0
        ke = -1
        while True:
            if dr == 1:
                z = g.find(0, p + 1) - 1
                if ke < 0 and p < e <= z:
                    ke = k + e - p
                if p < s <= z:
                    c = k + s - p
                    return -1 if ke < 0 else min(ke, c - ke)
                k += z - p
            elif dr == -1:
                z = g.rfind(0, 0, p) + 1
                if ke < 0 and z <= e < p:
                    ke = k + p - e
                if z <= s < p:
                    c = k + p - s
                    return -1 if ke < 0 else min(ke, c - ke)
                k += p - z
            else:
                r, c = divmod(p, W)
                t = c * H + r
                if dr == W:
                    n = T.find(0, t + 1) - 1 - t
                    if ke < 0 and c == ec and r < er <= r + n:
                        ke = k + er - r
                    if c == sc and r < sr <= r + n:
                        c = k + sr - r
                        return -1 if ke < 0 else min(ke, c - ke)
                    z = p + n * W
                else:
                    n = t - T.rfind(0, 0, t) - 1
                    if ke < 0 and c == ec and r - n <= er < r:
                        ke = k + r - er
                    if c == sc and r - n <= sr < r:
                        c = k + r - sr
                        return -1 if ke < 0 else min(ke, c - ke)
                    z = p - n * W
                k += n
                p = z
                if g[p - 1]:
                    dr = -1
                elif g[p + 1]:
                    dr = 1
                else:
                    break
                continue
            p = z
            if g[p - W]:
                dr = -W
            elif g[p + W]:
                dr = W
            else:
                break
        # dead end: S's component is a path, so this way is the only way to
        # any E found on it
        if ke >= 0:
            return ke
    return -1


def main():
    ind = os.environ.get('MAKEFUN_INPUT_DIR') or '/input'
    outd = os.environ.get('MAKEFUN_OUTPUT_DIR') or '/output'
    names = os.listdir(ind)
    name = next((n for n in names if n[-3:] == '.in'), names[0])
    with open(ind + '/' + name, 'rb') as f:
        data = f.read()
    if data[-1:] != b'\n':
        data += b'\n'
    # Each maze's rows sit in the file as a flat grid of width C+1: the LF
    # after a row is the wall between that row's last cell and the next
    # row's first. Open cells -> '1', walls and LFs -> '0'.
    tr = data.translate(bytes.maketrans(b'.SE#\n', b'11100'))
    tb = None
    nl = data.index(b'\n')
    t = int(data[:nl])
    pos = nl + 1
    out = []
    find = data.find
    for _ in range(t):
        nl = data.index(b'\n', pos)
        r, c = data[pos:nl].split()
        W = int(c) + 1
        Wm = W - 1
        st = nl + 1
        en = st + int(r) * W
        pos = en
        s = find(b'S', st, en)
        e = find(b'E', st, en)
        # Bit k of op is string index L-1-k, so a cell's neighbours are
        # bits k+-1 and k+-W; bits outside the grid are never set.
        op = int(tr[st:en], 2)
        # Open 2x2 blocks: none in corridor mazes (serpentine, spiral,
        # perfect, braided), where per-cell work beats the bitset flood.
        q = op & (op >> 1)
        q &= q >> W
        oc = op.bit_count()
        if q.bit_count() * 20 >= oc:
            # Bidirectional bitset flood, one BFS layer per step, sides
            # alternating. The grid is bipartite, so a side's next layer is
            # neighbours(layer) & open & ~previous layer: no visited set.
            # While the two searched sets are disjoint, a new S layer a+1
            # can only touch E's current layer b, so they meet at a+1+b.
            # A step costs about 3 + L/800 cell visits of the BFS below, which
            # visits at most oc cells: past twice that (long wide corridors),
            # hand the maze to the per-cell code.
            lim = oc * 1600 // (2400 + en - st)
            fs = 1 << (en - 1 - s)
            fe = 1 << (en - 1 - e)
            ps = pe = 0
            d = 0
            while True:
                if d > lim:
                    d = -2
                    break
                d += 1
                u = fs | (fs << Wm)
                x = ((u << 1) | (u >> W)) & op
                n = x ^ (x & ps)
                if not n:
                    d = -1
                    break
                if n & fe:
                    break
                ps = fs
                fs = n
                d += 1
                u = fe | (fe << Wm)
                x = ((u << 1) | (u >> W)) & op
                n = x ^ (x & pe)
                if not n:
                    d = -1
                    break
                if n & fs:
                    break
                pe = fe
                fe = n
            if d != -2:
                out.append(d)
                continue
        if tb is None:
            tb = tr.translate(bytes.maketrans(b'01', b'\x00\x01'))
        pad = bytes(W)
        gb = pad + tb[st:en] + pad
        s += W - st
        e += W - st
        # Cells with 3 or 4 open neighbours.
        a = op << 1
        b = op >> 1
        x = op << W
        y = op >> W
        j = ((a & b & (x | y)) | (x & y & (a | b))) & op
        if not j:
            out.append(walk(gb, W, s, e))
            continue
        g = bytearray(gb)
        g[s] = 0
        if j.bit_count() * 50 < oc:
            # Few junctions: frontiers are a cell or two wide, so one
            # growing queue with a distance list beats a list per layer.
            dist = [0] * len(g)
            fr = [s]
            ap = fr.append
            ans = -1
            for p in fr:
                nd = dist[p] + 1
                q = p - 1
                if g[q]:
                    g[q] = 0
                    dist[q] = nd
                    ap(q)
                q = p + 1
                if g[q]:
                    g[q] = 0
                    dist[q] = nd
                    ap(q)
                q = p - W
                if g[q]:
                    g[q] = 0
                    dist[q] = nd
                    ap(q)
                q = p + W
                if g[q]:
                    g[q] = 0
                    dist[q] = nd
                    ap(q)
                if not g[e]:
                    ans = dist[e]
                    break
            out.append(ans)
            continue
        # Layered BFS over the flat padded grid.
        fr = [s]
        d = 0
        ans = -1
        while fr:
            d += 1
            nx = []
            ap = nx.append
            for p in fr:
                q = p - 1
                if g[q]:
                    g[q] = 0
                    ap(q)
                q = p + 1
                if g[q]:
                    g[q] = 0
                    ap(q)
                q = p - W
                if g[q]:
                    g[q] = 0
                    ap(q)
                q = p + W
                if g[q]:
                    g[q] = 0
                    ap(q)
            if not g[e]:
                ans = d
                break
            fr = nx
        out.append(ans)
    if name[-3:] == '.in':
        name = name[:-3]
    with open(outd + '/' + name + '.out', 'w') as f:
        f.write('\n'.join(map(str, out)) + '\n')


main()
# Output is written and closed; skip interpreter teardown.
os._exit(0)
