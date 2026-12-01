def longest_common_subsequence(X, Y, m, n):
    from bisect import bisect_left
    if not m or not n:
        return 0
    a, b = X[:m], Y[:n]
    if len(a) < len(b):
        a, b = b, a
    positions = {}
    for i, c in enumerate(b):
        positions.setdefault(c, []).append(i)
    tails = []
    for c in a:
        for p in reversed(positions.get(c, ())):
            k = bisect_left(tails, p)
            if k == len(tails):
                tails.append(p)
            else:
                tails[k] = p
    return len(tails)