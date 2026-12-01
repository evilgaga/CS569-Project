def longest_common_subsequence(X, Y, m, n):
    from bisect import bisect_left

    if m == 0 or n == 0:
        return 0
    if m < n:
        X, Y, m, n = Y, X, n, m
    postings = {}
    for j in range(n):
        postings.setdefault(Y[j], []).append(j)
    endpoints = []
    for i in range(m):
        for p in reversed(postings.get(X[i], ())):
            k = bisect_left(endpoints, p)
            if k == len(endpoints):
                endpoints.append(p)
            else:
                endpoints[k] = p
    return len(endpoints)