def longest_common_subsequence(X, Y, m, n):
    if m < n:
        X, Y, m, n = Y, X, n, m
    if n == 0:
        return 0
    masks = {}
    bit = 1
    for j in range(n):
        ch = Y[j]
        masks[ch] = masks.get(ch, 0) | bit
        bit <<= 1
    frontier = 0
    for i in range(m):
        matches = masks.get(X[i], 0)
        if matches:
            combined = frontier | matches
            frontier = combined & ~(combined - ((frontier << 1) | 1))
    return frontier.bit_count()