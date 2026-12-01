def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0
    if n > m:
        X, Y = Y, X
        m, n = n, m
    masks = {}
    bit = 1
    for j in range(n):
        c = Y[j]
        masks[c] = masks.get(c, 0) | bit
        bit <<= 1
    frontier = 0
    for i in range(m):
        union = frontier | masks.get(X[i], 0)
        frontier = union & ~(union - ((frontier << 1) | 1))
    return frontier.bit_count()
