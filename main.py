import os


def bbmc_mis(n, adj):
    """Size of a maximum independent set: max-clique branch and bound
    (bitset greedy coloring, Tomita-style) on the complement graph."""
    full = (1 << n) - 1
    cadj = [full ^ adj[i] ^ (1 << i) for i in range(n)]
    deg = [a.bit_count() for a in adj]
    # Greedy independent set, lowest degree first: initial lower bound.
    blocked = 0
    best = 0
    for i in sorted(range(n), key=deg.__getitem__):
        bit = 1 << i
        if not blocked & bit:
            best += 1
            blocked |= adj[i] | bit

    def expand(P, depth):
        nonlocal best
        # Greedy coloring of the complement graph, bitset style: each
        # color class is a clique of the original graph, so the color
        # number bounds how many more vertices an independent set can add.
        verts = []
        colors = []
        vappend = verts.append
        cappend = colors.append
        uncolored = P
        color = 0
        ca = cadj
        while uncolored:
            color += 1
            avail = uncolored
            while avail:
                lsb = avail & -avail
                v = lsb.bit_length() - 1
                vappend(v)
                cappend(color)
                uncolored ^= lsb
                avail &= ~ca[v]
                avail &= ~lsb
        for i in range(len(verts) - 1, -1, -1):
            if depth + colors[i] <= best:
                return
            v = verts[i]
            new_p = P & ca[v]
            if new_p:
                expand(new_p, depth + 1)
            elif depth + 1 > best:
                best = depth + 1
            P &= ~(1 << v)

    expand(full, 0)
    return best


def hybrid_mis(n, adj):
    """Leaf/isolated reduction plus connected-component splitting,
    with the bitset branch and bound on each remaining core."""
    mask = (1 << n) - 1
    add = 0
    while mask:
        m = mask
        found = -1
        found_nb = 0
        while m:
            lsb = m & -m
            v = lsb.bit_length() - 1
            m ^= lsb
            nb = adj[v] & mask
            if nb & (nb - 1) == 0:  # degree 0 or 1: always take v
                found = v
                found_nb = nb
                break
        if found < 0:
            break
        add += 1
        mask &= ~(found_nb | (1 << found))
    total = add
    while mask:
        lsb = mask & -mask
        comp = lsb
        frontier = lsb
        while frontier:
            nb = 0
            f = frontier
            while f:
                b = f & -f
                nb |= adj[b.bit_length() - 1]
                f ^= b
            frontier = nb & mask & ~comp
            comp |= frontier
        mask ^= comp
        verts = []
        c = comp
        while c:
            b = c & -c
            verts.append(b.bit_length() - 1)
            c ^= b
        if len(verts) == 1:
            total += 1
            continue
        # Relabel the component by ascending degree for the coloring.
        verts.sort(key=lambda v: (adj[v] & comp).bit_count())
        idx = {v: i for i, v in enumerate(verts)}
        sub = [0] * len(verts)
        for i, v in enumerate(verts):
            nb = adj[v] & comp
            s = 0
            while nb:
                b = nb & -nb
                s |= 1 << idx[b.bit_length() - 1]
                nb ^= b
            sub[i] = s
        total += bbmc_mis(len(verts), sub)
    return total


def cover_size(n, adj):
    """Minimum vertex cover size = n - maximum independent set size."""
    if n == 0:
        return 0
    degs = [a.bit_count() for a in adj]
    if min(degs) <= 1:
        return n - hybrid_mis(n, adj)
    # Connected?  A disconnected graph is cheaper component by component.
    seen = 1
    frontier = 1
    while frontier:
        nb = 0
        f = frontier
        while f:
            b = f & -f
            nb |= adj[b.bit_length() - 1]
            f ^= b
        frontier = nb & ~seen
        seen |= frontier
    if seen != (1 << n) - 1:
        return n - hybrid_mis(n, adj)
    return n - bbmc_mis(n, adj)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = None
    for entry in os.listdir(in_dir):
        if entry.endswith(".in"):
            name = entry
            break
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = list(map(int, fh.read().split()))
    bits = [1 << i for i in range(40)]
    pos = 1
    answers = []
    append = answers.append
    for _ in range(data[0]):
        n = data[pos]
        m = data[pos + 1]
        pos += 2
        adj = [0] * n
        for _ in range(m):
            u = data[pos]
            v = data[pos + 1]
            pos += 2
            adj[u] |= bits[v]
            adj[v] |= bits[u]
        append(str(cover_size(n, adj)))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as fh:
        fh.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
