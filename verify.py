#!/usr/bin/env python3
"""Finite checks for unit-length directed distance preservers. Python >= 3.8, standard library, unit arcs only."""

from collections import Counter, defaultdict, deque
from itertools import product
from math import comb, factorial, isqrt, prod


def arcs(path):
    return zip(path, path[1:])


def graph_stats(adj):
    indeg = [0] * len(adj)
    for u, out in enumerate(adj):
        assert u not in out and len(set(out)) == len(out)
        for v in out:
            indeg[v] += 1
    return len(adj), sum(indeg), sum(comb(d, 2) for d in indeg)


def bfs(adj, sources, target=None, parent=None):
    """Unit-hop BFS. Path multiplicities are capped at two."""
    queue = deque(sources)
    dist = [-1] * len(adj)
    ways = bytearray(len(adj))
    for s in queue:
        assert dist[s] == -1
        dist[s], ways[s] = 0, 1
    while queue:
        u = queue.popleft()
        if u == target:  # All predecessors in the preceding layer were processed.
            break
        nd = dist[u] + 1
        for v in adj[u]:
            if dist[v] == -1:
                dist[v] = nd
                ways[v] = ways[u]
                if parent is not None:
                    parent[v] = u
                queue.append(v)
            elif dist[v] == nd:
                ways[v] = 2
    return dist, ways


def raw_traffic(adj, paths):
    n, m, branches = graph_stats(adj)
    counts = Counter()
    for path in paths:
        t = path[-1]
        dist, ways = bfs(adj, [path[0]], t)
        assert 0 <= dist[t] < len(path)
        if dist[t] < len(path) - 1:
            counts["shorter"] += 1
        elif ways[t] == 2:
            counts["tie"] += 1
        else:
            counts["unique"] += 1
    print("unit union n=%d m=%d p=%d branches=%d" %
          (n, m, len(paths), branches), dict(counts))
    return counts


def branching_controls():
    # Opposite orders, then an affine layered system with many ties.
    for n in (4, 16, 100):
        adj = [[] for _ in range(n)]
        paths = [list(range(n)), list(reversed(range(n)))]
        for path in paths:
            for u, v in arcs(path):
                adj[u].append(v)
        assert graph_stats(adj)[2] == n - 2 > comb(len(paths), 2)
        assert raw_traffic(adj, paths) == {"unique": 2}
    for r in (3, 5, 7):
        paths = [[i*r + (y-i*x) % r for i in range(r)]
                 for x, y in product(range(r), repeat=2)]
        adj = [[] for _ in range(r*r)]
        for path in paths:
            for u, v in arcs(path):
                adj[u].append(v)
        assert graph_stats(adj)[2] == r*(r-1)*comb(r, 2)
        assert raw_traffic(adj, paths) == {"tie": r*r}


def grid_parameters(k, q):
    N = q**(2*k)
    p0 = k*prod(min(q*q, (a+1)*(q-1)+1) for a in range(k-1))
    A = 4*k*k*q
    B = 4*A*q
    W = k*B**k
    return N, p0, A, B, W


def check_heights(k, N, F, ranks, lists):
    """Check the affine lower bound for the height deficit across a passage."""
    for j, path in lists:
        for u, v in arcs(path):
            sigma = F[v][j] - F[u][j]
            for i in range(k):
                M = k*k+i*i
                delta_F = F[v][i]-F[u][i]
                delta_rank = ranks[v][i]-ranks[u][i]
                alpha = M*N*(sigma-delta_F)
                beta = M-(i-j)**2 - M*delta_rank - 2*abs(i-j)
                # Lower bound alpha*L + beta*(L-1)
                # equals alpha + (alpha+beta)*(L-1).
                if i == j:
                    assert alpha == beta == 0
                else:
                    assert alpha >= k*N*M and alpha+beta > 0


def grid_test(k, q):
    """Build the index lists, check transition certificates, test raw unit arcs."""
    N, p0, A, B, W = grid_parameters(k, q)
    vertices = list(product(range(q), repeat=2*k))
    digits = range(k)

    def slope(i, j):
        assert i != j
        return (j-i) % k - 1

    def label(x, j):
        return tuple(x[2*i+1] + slope(i, j)*x[2*i] for i in digits if i != j)

    def key(x, j):
        return tuple(-q*x[2*i] + x[2*i+1] if i == j else x[2*i]
                     for i in digits)

    def scores(x):
        h = []
        for j in digits:
            total = 0
            for i in digits:
                if i == j:
                    value = -A*x[2*i]
                else:
                    a = slope(i, j)
                    value = -(2*a+1)*x[2*i+1] - a*a*x[2*i]
                total = B*total + value
            assert -B**k < 2*total <= 0
            h.append(total)
        return [k*y - sum(h) for y in h]

    F = list(map(scores, vertices))
    adj = [[] for _ in vertices]
    endpoints = set()
    ranks = [[-1]*k for _ in vertices]
    lists = []
    for j in digits:
        classes = defaultdict(list)
        for v, x in enumerate(vertices):
            classes[label(x, j)].append(v)
        assert k*len(classes) == p0
        for path in classes.values():
            path.sort(key=lambda v: key(vertices[v], j))
            assert len(path) >= q*q
            for pos, v in enumerate(path):
                assert ranks[v][j] == -1
                ranks[v][j] = pos
            endpoints.add((path[0], path[-1]))
            total = 0
            for u, v in arcs(path):
                delta = [F[v][i] - F[u][i] for i in digits]
                sigma = delta[j]
                assert k-1 <= sigma < W
                assert all(sigma >= delta[i] + k for i in digits if i != j)
                total += sigma
                adj[u].append(v)
            assert total == F[path[-1]][j] - F[path[0]][j]
            lists.append((j, path))
    assert all(min(row) >= 0 for row in ranks)
    check_heights(k, N, F, ranks, lists)
    paths = [path for _, path in lists]
    assert p0 == len(endpoints) == len(paths)
    starts = Counter(path[0] for path in paths)
    branches = N*comb(k, 2) - (k-1)*p0 + sum(comb(d, 2) for d in starts.values())
    assert graph_stats(adj) == (N, k*N-p0, branches)
    if (k, q) == (2, 3):
        competing = (6, 9, 10, 11, 42, 43, 44, 47, 78, 27, 28,
                     29, 60, 61, 62, 57, 58, 59, 54, 55, 56)
        assert all(v in adj[u] for u, v in arcs(competing))
        assert any(p[0] == 6 and p[-1] == 56 and len(p) == 27 for p in paths)
        assert len(competing) == 21
    return raw_traffic(adj, paths)


def block(k, L):
    """Identify coincident lattice points and retain each line in traversal order."""
    points = {}
    lines = {}
    for i, c, b in product(range(k), range(k*k), range(k*L)):
        line = []
        for t in range(L):
            x, y = c - 2*i*b + (k*k-i*i)*t, b + i*t
            assert x + 2*i*y == c + (k*k+i*i)*t
            assert -2*k*k*L <= x < k*k*L and 0 <= y < 2*k*L
            line.append(points.setdefault((x, y), len(points)))
        lines[i, c, b] = line
    D = k**3*L
    assert D*L <= len(points) <= 6*D*L
    adj = [[] for _ in points]
    for i in range(k):
        seen = set()
        for c, b in product(range(k*k), range(k*L)):
            line = lines[i, c, b]
            seen.update(line)
            for u, v in arcs(line):
                adj[u].append(v)
        assert len(seen) == D*L
    assert graph_stats(adj)[1] == k*D*(L-1)
    for i in range(k):
        height = [x + 2*i*y for x, y in points]
        for (j, _, _), line in lines.items():
            gain = k*k+i*i-(i-j)**2
            assert all(height[v]-height[u] == gain for u, v in arcs(line))
    return adj, lines


def block_test(k, L):
    adj, lines = block(k, L)
    # Offset c can drop by one at no cost on a *single* visit.
    assert lines[0, 1, 0][0] == lines[1, 1, 0][0]
    assert lines[1, 1, 0][1] == lines[0, 0, 1][1]
    s, t = lines[0, 1, 0][0], lines[0, 0, 1][-1]
    assert bfs(adj, [s], t)[0][t] == L-1
    for i, c in product(range(k), range(k*k)):
        group = [lines[i, c, b] for b in range(k*L)]
        dist, ways = bfs(adj, [line[0] for line in group])
        for line in group:
            for t, v in enumerate(line):
                assert dist[v] == t and ways[v] == 1
    print("block k=%d L=%d n=%d m=%d branches=%d" %
          ((k, L) + graph_stats(adj)))


def lift(k, N, lists, scores, r, L, reuse=False):
    """Construct the whole directed unit graph for a small transition table.

    Here r controls sharing. Small examples use the same construction even
    when r is smaller than the value sufficient for the asymptotic count.
    """
    micro, lines = block(k, L)
    size = len(micro)
    adj = [[v + a*size for v in row] for a in range(N) for row in micro]
    D = k**3*L
    groups_per_edge = D//r
    expected_n, expected_m = N*size, N*k*D*(L-1)
    used = set()
    requests = {}
    for i, path in lists:
        assert len(set(path)) == len(path)
        for a in path:
            assert (i, a) not in used
            used.add((i, a))
        hops = len(path)*(L-1)
        for h, (a, z) in enumerate(arcs(path)):
            d = 0 if reuse else h
            step = r**d
            assert L % (r*step) == 0
            length = N*L*scores[a, z]
            hops += length
            expected_n += groups_per_edge*(length-1)
            expected_m += groups_per_edge*(length-2+2*r)
            for c in range(k*k):
                for base in range(k*L):
                    if (base//step) % r:
                        continue
                    first = len(adj)
                    last = first + length - 2
                    adj.extend([v+1] for v in range(first, last))
                    adj.append([])
                    for digit in range(r):
                        b = base + digit*step
                        u = a*size + lines[i, c, b][-1]
                        v = z*size + lines[i, c, b][0]
                        adj[u].append(first)
                        adj[last].append(v)
        for c, b in product(range(k*k), range(k*L)):
            s = path[0]*size + lines[i, c, b][0]
            t = path[-1]*size + lines[i, c, b][-1]
            assert (s, t) not in requests
            requests[s, t] = hops
    assert used == set(product(range(k), range(N)))
    assert graph_stats(adj)[:2] == (expected_n, expected_m)
    assert len(requests) == D*len(lists)
    return adj, requests


def audit_lift(name, example, reuse=False):
    adj, requests = lift(*example, reuse=reuse)
    n, m, branches = graph_stats(adj)
    parent = [-1]*n
    forced = set()
    for (s, t), hops in requests.items():
        dist, ways = bfs(adj, [s], t, parent)
        assert dist[t] == hops
        assert ways[t] == (2 if reuse else 1)
        if reuse:
            continue
        v = t
        for _ in range(hops):
            u = parent[v]
            assert v in adj[u] and dist[u]+1 == dist[v]
            forced.add((u, v))
            v = u
        assert v == s
    if not reuse:
        assert len(forced) == m
    print("%s n=%d m=%d p=%d branches=%d %s" %
          (name, n, m, len(requests), branches,
           "all tied" if reuse else "all unique, every arc covered"))


def lift_tests():
    # For two opposite lists the sharing factor k*N*max(score) is already 4.
    pair = (2, 2, [(0, (0, 1)), (1, (1, 0))], {(0, 1): 1, (1, 0): 1}, 4, 4)
    audit_lift("one transition", pair)
    opposite = (2, 3, [(0, (0, 1, 2)), (1, (2, 1, 0))],
                {(0, 1): 1, (1, 2): 1, (2, 1): 1, (1, 0): 1}, 2, 4)
    audit_lift("two digits", opposite)
    audit_lift("repeated digit", opposite, reuse=True)

    # The two-transition bypass 0 -> 4 -> 3 competes with 0 -> 1 -> 2 -> 3.
    # Singletons supply the remaining colors at each index.
    lists = [(0, (0, 1, 2, 3)), (0, (4,)), (1, (1, 0, 4)), (1, (2,)),
             (1, (3,)), (2, (4, 3, 2, 1)), (2, (0,))]
    scores = {(a, b): (2 if 4 in (a, b) else 1)
              for _, path in lists for a, b in arcs(path)}
    audit_lift("bypass", (3, 5, lists, scores, 2, 8))
    # Destroy the strict comparison for the first list, keeping all arcs unit.
    flat = {e: 1 for e in scores}
    adj, requests = lift(3, 5, lists, flat, 2, 8)
    savings = Counter()
    for (s, t), hops in list(requests.items())[:3**3*8]:
        dist, _ = bfs(adj, [s], t)
        savings[hops-dist[t]] += 1
    assert savings == {47: 100, 48: 116}
    print("equalized passages, first list, hops saved", dict(savings))


def digit_test(r, h, copies):
    """Count every history of changing digits, starting at each possible label."""
    size = copies*r**h
    for original in range(size):
        counts = Counter({original: 1})
        for pos in range(h):
            step = r**pos
            new = Counter()
            for b, count in counts.items():
                base = b - ((b//step) % r)*step
                for z in range(r):
                    new[base + z*step] += count
            counts = new
            assert len(counts) == r**(pos+1) and max(counts.values()) == 1
            assert counts[original] == 1
    print("digit histories r=%d h=%d copies=%d passed" % (r, h, copies))


def budget_tests():
    # Cancel L or L^2 before evaluating large examples. W is an upper bound.
    for k in range(2, 65):
        q = k*k*factorial(k)
        N, p0, A, B, W = grid_parameters(k, q)
        r = k*N*W
        assert p0 <= factorial(k)*q**(k-1) == isqrt(N)//(k*k)
        assert k*(p0*k**3)**2 <= N*k**3
        assert (k*N-p0)*N*W <= N*r
        assert 2*A*(q-1) < B-1
        assert r <= N**8
        # With L >= 2, cancel L^2 from a lower bound on the
        # internal arc count and the largest padded order in the rounding bound.
        if k > 56:
            assert N*k**4 > 2*(28*N*k**3)
    # At k=2 the giant minimum L and threshold can still be stored as integers.
    k, q = 2, 8
    N, p0, _, _, W = grid_parameters(k, q)
    r = k*N*W
    L0 = r**N
    threshold = 7*N*k**3*L0**2
    for a in (1, 2, 3, 17, 101):
        for n in (threshold*a*a, threshold*(a+1)**2-1):
            L = L0*isqrt(n//threshold)
            D = k**3*L
            assert L == a*L0 and L % L0 == 0
            assert k*(p0*D)**2 <= N*D*L <= 7*N*D*L <= n < 28*N*D*L
            assert 56*N*k*D*(L-1) >= k*n
            assert (N*k*D*(L-1))**2 >= n
    print("budgets k=2..64, rounding at k=2, threshold bits=%d" %
          threshold.bit_length())


def main():
    if not __debug__:
        raise RuntimeError("Run without -O so all assertions execute.")
    branching_controls()
    for k, q, result in [
        (2, 2, {"unique": 4}),
        (2, 3, {"unique": 3, "shorter": 3}),
        (2, 8, {"unique": 8, "shorter": 8}),
        (3, 2, {"unique": 4, "shorter": 12, "tie": 2}),
        (3, 6, {"unique": 12, "shorter": 186}),
        (4, 2, {"unique": 20, "shorter": 64, "tie": 12}),
    ]:
        assert grid_test(k, q) == result
    for k, L in [(2, 4), (3, 3), (4, 6), (5, 8), (8, 6)]:
        block_test(k, L)
    for r, h, copies in [(2, 7, 2), (3, 4, 3), (5, 3, 2)]:
        digit_test(r, h, copies)
    lift_tests()
    budget_tests()
    print("PASS: all finite checks completed")


if __name__ == "__main__":
    main()
