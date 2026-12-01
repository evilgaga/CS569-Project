def longest_common_subsequence(X, Y, m, n):
    from bisect import bisect_left
    if not m or not n:
        return 0
    if n > m:
        X, Y, m, n = Y, X, n, m
    postings = {}
    for j in range(n):
        postings.setdefault(Y[j], []).append(j)
    tails = []
    for i in range(m):
        positions = postings.get(X[i])
        if positions is None:
            continue
        for p in reversed(positions):
            k = bisect_left(tails, p)
            if k == len(tails):
                tails.append(p)
            else:
                tails[k] = p
    return len(tails)