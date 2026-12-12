import os


def main():
    ind = os.environ.get('MAKEFUN_INPUT_DIR') or '/input'
    outd = os.environ.get('MAKEFUN_OUTPUT_DIR') or '/output'
    name = os.listdir(ind)[0]
    with open(ind + '/' + name, 'rb') as f:
        data = f.read()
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
        # perfect, braided), where a per-cell BFS beats the bitset flood.
        q = op & (op >> 1)
        q &= q >> W
        if q.bit_count() * 20 >= op.bit_count():
            # Bidirectional bitset flood, one BFS layer per step, sides
            # alternating. The grid is bipartite, so a side's next layer is
            # neighbours(layer) & open & ~previous layer: no visited set.
            # While the two searched sets are disjoint, a new S layer a+1
            # can only touch E's current layer b, so they meet at a+1+b.
            fs = 1 << (en - 1 - s)
            fe = 1 << (en - 1 - e)
            ps = pe = 0
            d = 0
            while True:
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
            out.append(d)
            continue
        if tb is None:
            tb = tr.translate(bytes.maketrans(b'01', b'\x00\x01'))
        pad = bytes(W)
        g = bytearray(pad + tb[st:en] + pad)
        s += W - st
        e += W - st
        g[s] = 0
        # Cells with 3 or 4 open neighbours.
        a = op << 1
        b = op >> 1
        x = op << W
        y = op >> W
        j = ((a & b & (x | y)) | (x & y & (a | b))) & op
        if j.bit_count() * 50 < op.bit_count():
            # Few junctions (serpentine, spiral): frontiers are a cell or
            # two wide, so one growing queue with a distance list is
            # cheaper than a list per layer.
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
    with open(outd + '/' + name[:-3] + '.out', 'w') as f:
        f.write('\n'.join(map(str, out)) + '\n')


main()
# Output is written and closed; skip interpreter teardown.
os._exit(0)
