def longest_common_subsequence(X, Y, m, n):
    from bisect import bisect_left
    if not m or not n:
        return 0
    if m > n:
        X, Y, m, n = Y, X, n, m
    positions = {}
    for i in range(m):
        positions.setdefault(X[i], []).append(i)
    tails = []
    for j in range(n):
        for p in reversed(positions.get(Y[j], ())):
            k = bisect_left(tails, p)
            if k == len(tails):
                tails.append(p)
            else:
                tails[k] = p
        if len(tails) == m:
            return m
    return len(tails)