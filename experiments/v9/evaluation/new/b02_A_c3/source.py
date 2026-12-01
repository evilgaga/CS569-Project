def longest_common_subsequence(X, Y, m, n):
    if not m or not n:
        return 0
    if n > m:
        X, Y, m, n = Y, X, n, m
    masks = {}
    bit = 1
    for j in range(n):
        c = Y[j]
        masks[c] = masks.get(c, 0) | bit
        bit <<= 1
    frontier = 0
    for i in range(m):
        matches = masks.get(X[i], 0)
        if matches:
            merged = frontier | matches
            frontier = merged & ~(merged - ((frontier << 1) | 1))
    return frontier.bit_count()