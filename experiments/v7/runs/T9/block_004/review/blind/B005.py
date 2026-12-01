def longest_common_subsequence(X, Y, m, n):
    from bisect import bisect_left
    if m == 0 or n == 0:
        return 0
    a, b = (X[:m], Y[:n])
    if len(a) < len(b):
        a, b = (b, a)
    positions = {}
    for j, ch in enumerate(b):
        positions.setdefault(ch, []).append(j)
    tails = []
    for ch in a:
        for j in reversed(positions.get(ch, ())):
            k = bisect_left(tails, j)
            if k == len(tails):
                tails.append(j)
            else:
                tails[k] = j
    return len(tails)
