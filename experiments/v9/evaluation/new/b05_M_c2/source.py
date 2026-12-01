def longest_common_subsequence(X, Y, m, n):
    from bisect import bisect_left
    if not m or not n:
        return 0
    if n > m:
        X, Y, m, n = Y, X, n, m
    positions = {}
    for j in range(n):
        positions.setdefault(Y[j], []).append(j)
    tails = []
    for i in range(m):
        for p in reversed(positions.get(X[i], ())):
            k = bisect_left(tails, p)
            if k == len(tails):
                tails.append(p)
            else:
                tails[k] = p
    return len(tails)