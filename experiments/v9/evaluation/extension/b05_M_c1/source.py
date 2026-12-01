def longest_common_subsequence(X, Y, m, n):
    from bisect import bisect_left

    if m == 0 or n == 0:
        return 0
    if n > m:
        X, Y, m, n = Y, X, n, m

    positions = {}
    for j in range(n):
        positions.setdefault(Y[j], []).append(j)

    endpoints = []
    for i in range(m):
        matches = positions.get(X[i])
        if matches is None:
            continue
        for p in reversed(matches):
            k = bisect_left(endpoints, p)
            if k == len(endpoints):
                endpoints.append(p)
            else:
                endpoints[k] = p
    return len(endpoints)