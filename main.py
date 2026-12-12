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
    K = 4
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
        op = int(tr[st:en], 2)
        # Open 2x2 blocks: none in corridor mazes (serpentine, spiral,
        # perfect, braided), where a per-cell BFS beats the bitset flood.
        q = op & (op >> 1)
        q &= q >> W
        if q.bit_count() * 20 < op.bit_count():
            if tb is None:
                tb = tr.translate(bytes.maketrans(b'01', b'\x00\x01'))
            pad = bytes(W)
            g = bytearray(pad + tb[st:en] + pad)
            s += W - st
            e += W - st
            g[s] = 0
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
            continue
        # Bitset flood, one BFS layer per step. Bit k is string index
        # L-1-k, so a cell's neighbours are bits k+-1 and k+-W. The grid is
        # bipartite, so layer d+1 = neighbours(layer d) & open & ~layer d-1:
        # no visited set is needed. The layers are kept shifted down to a
        # row-aligned base a few rows below the frontier, so a step costs
        # the frontier's span, not the whole grid.
        sbit = en - 1 - s
        ebit = en - 1 - e
        b = sbit // W - K
        if b < 0:
            b = 0
        base = b * W
        opb = op >> base
        f = 1 << (sbit - base)
        prev = 0
        ebr = 1 << (ebit - base) if ebit >= base else 0
        d = 0
        while True:
            d += 1
            u = f | (f << Wm)
            x = ((u << 1) | (u >> W)) & opb
            n = x ^ (x & prev)
            if not n:
                d = -1
                break
            if n & ebr:
                break
            prev = f
            f = n
            if not d & 3:
                nb = b + ((f & -f).bit_length() - 1) // W - K
                if nb < 0:
                    nb = 0
                if nb != b:
                    sh = (nb - b) * W
                    if sh > 0:
                        f >>= sh
                        prev >>= sh
                    else:
                        f <<= -sh
                        prev <<= -sh
                    b = nb
                    base = b * W
                    opb = op >> base
                    ebr = 1 << (ebit - base) if ebit >= base else 0
        out.append(d)
    with open(outd + '/' + name[:-3] + '.out', 'w') as f:
        f.write('\n'.join(map(str, out)) + '\n')


main()
# Output is written and closed; skip interpreter teardown.
os._exit(0)
