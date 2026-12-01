def longest_common_subsequence(X, Y, m, n):
    from bisect import bisect_left
    if not m or not n:
        return 0
    a, b = X[:m], Y[:n]
    if len(a) > len(b):
        a, b = b, a
    positions = {}
    for i, ch in enumerate(a):
        positions.setdefault(ch, []).append(i)
    tails = []
    for ch in b:
        for pos in reversed(positions.get(ch, ())):
            k = bisect_left(tails, pos)
            if k == len(tails):
                tails.append(pos)
            else:
                tails[k] = pos
    return len(tails)