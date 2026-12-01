def longest_common_subsequence(X, Y, m, n):
    from bisect import bisect_left
    if not m or not n:
        return 0
    if m < n:
        X, Y, m, n = Y, X, n, m
    positions = {}
    for j, c in enumerate(Y[:n]):
        positions.setdefault(c, []).append(j)
    tails = []
    for c in X[:m]:
        for j in reversed(positions.get(c, ())):
            k = bisect_left(tails, j)
            if k == len(tails):
                tails.append(j)
            else:
                tails[k] = j
    return len(tails)