def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0
    if m > n:
        X, Y = Y, X
        m, n = n, m

    masks = {}
    bit = 1
    for i in range(m):
        c = X[i]
        masks[c] = masks.get(c, 0) | bit
        bit <<= 1

    frontier = 0
    for j in range(n):
        matches = masks.get(Y[j], 0)
        combined = frontier | matches
        shifted = (frontier << 1) | 1
        frontier = combined & ~(combined - shifted)
    return frontier.bit_count()
