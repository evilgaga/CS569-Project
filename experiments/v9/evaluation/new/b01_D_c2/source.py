def longest_common_subsequence(X, Y, m, n):
    from bisect import bisect_left
    if not m or not n:
        return 0
    if m > n:
        X, Y, m, n = Y, X, n, m
    positions = {}
    for i, ch in enumerate(X[:m]):
        positions.setdefault(ch, []).append(i)
    tails = []
    for ch in Y[:n]:
        for pos in reversed(positions.get(ch, ())):
            k = bisect_left(tails, pos)
            if k == len(tails):
                tails.append(pos)
            else:
                tails[k] = pos
    return len(tails)