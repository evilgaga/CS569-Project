def longest_common_subsequence(X, Y, m, n):
    from bisect import bisect_left
    if m == 0 or n == 0:
        return 0
    if m < n:
        X, Y = (Y, X)
        m, n = (n, m)
    positions = {}
    for j in range(n):
        positions.setdefault(Y[j], []).append(j)
    tails = []
    for i in range(m):
        for j in reversed(positions.get(X[i], ())):
            k = bisect_left(tails, j)
            if k == len(tails):
                tails.append(j)
            else:
                tails[k] = j
    return len(tails)
