import os


def _kruskal(n, edges):
    """MST weight from packed edges already sorted by weight, or -1."""
    parent = list(range(n))
    size = [1] * n
    need = n - 1
    total = 0
    taken = 0
    for e in edges:
        uv = e & 4294967295
        u = uv >> 16
        v = uv & 65535
        if parent[u] == parent[v]:
            continue
        ru = u
        while parent[ru] != ru:
            parent[ru] = parent[parent[ru]]
            ru = parent[ru]
        rv = v
        while parent[rv] != rv:
            parent[rv] = parent[parent[rv]]
            rv = parent[rv]
        if ru != rv:
            if size[ru] < size[rv]:
                ru, rv = rv, ru
            parent[rv] = ru
            size[ru] += size[rv]
            total += e >> 32
            taken += 1
            if taken == need:
                return total
    return -1


def _counting(n, edges, mx):
    """Kruskal via counting sort; wins when weights are small (<= 40000),
    where bucketing beats comparison-sorting 100k packed ints."""
    buckets = [[] for _ in range(mx + 1)]
    for e in edges:
        buckets[e >> 32].append(e & 4294967295)
    parent = list(range(n))
    size = [1] * n
    need = n - 1
    total = 0
    taken = 0
    for w, bucket in enumerate(buckets):
        for e in bucket:
            u = e >> 16
            v = e & 65535
            if parent[u] == parent[v]:
                continue
            ru = u
            while parent[ru] != ru:
                parent[ru] = parent[parent[ru]]
                ru = parent[ru]
            rv = v
            while parent[rv] != rv:
                parent[rv] = parent[parent[rv]]
                rv = parent[rv]
            if ru != rv:
                if size[ru] < size[rv]:
                    ru, rv = rv, ru
                parent[rv] = ru
                size[ru] += size[rv]
                total += w
                taken += 1
                if taken == need:
                    return total
    return -1


def solve() -> None:
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        data = f.read()

    # Parse only the header first: two cases need no edge parsing at all.
    nl = data.find(b"\n")
    head = data[:nl].split() if nl >= 0 else data.split()
    n = int(head[0])
    m = int(head[1]) if len(head) > 1 else 0

    if n == 1:
        ans = 0
    elif m < n - 1:
        ans = -1
    else:
        # Pack each non-loop edge into one int: w in the high bits, then
        # u and v in 16 bits each (n <= 50000 < 65536). Sorting packed
        # ints sorts by weight, and avoids tuple allocation/comparison.
        # The map iterator converts tokens in C on demand, so no
        # intermediate list of 300k ints is built.
        it = map(int, data.split())
        next(it)
        next(it)
        edges = [(w << 32) | (u << 16) | v
                 for u, v, w in zip(it, it, it) if u != v]

        ans = None
        # Counting sort only pays when weights are small. A small-weight
        # file is short (<= 18 bytes per edge line), so gate the max
        # scan on file size and skip it entirely on huge-weight tests.
        if edges and len(data) <= 19 * m + 32:
            mx = max(edges) >> 32
            if mx <= 40000 and mx <= len(edges):
                ans = _counting(n, edges, mx)
        if ans is None:
            if len(edges) > 50 * n:
                # Very dense: the MST almost always sits inside the
                # smallest few n edges, so try those first and fall
                # back to the full sort if they do not connect.
                from heapq import nsmallest
                ans = _kruskal(n, nsmallest(6 * n, edges))
                if ans == -1:
                    edges.sort()
                    ans = _kruskal(n, edges)
            else:
                edges.sort()
                ans = _kruskal(n, edges)

    os.makedirs("/output", exist_ok=True)
    with open("/output/" + name[:-3] + ".out", "w") as f:
        f.write(str(ans) + "\n")


if __name__ == "__main__":
    solve()
