def longest_common_subsequence(X, Y, m, n):
    from bisect import bisect_left

    if not m or not n:
        return 0
    a, b = X[:m], Y[:n]
    if m > n:
        a, b = b, a
    positions = {}
    for i, c in enumerate(a):
        positions.setdefault(c, []).append(i)
    tails = []
    for c in b:
        matches = positions.get(c)
        if matches:
            for p in reversed(matches):
                k = bisect_left(tails, p)
                if k == len(tails):
                    tails.append(p)
                else:
                    tails[k] = p
    return len(tails)
