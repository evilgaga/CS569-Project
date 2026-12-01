def longest_common_subsequence(X, Y, m, n):
    if not m or not n:
        return 0
    if n > m:
        X, Y, m, n = Y, X, n, m
    masks = {}
    for j in range(n):
        c = Y[j]
        masks[c] = masks.get(c, 0) | (1 << j)
    state = 0
    for i in range(m):
        mask = masks.get(X[i], 0)
        if mask:
            merged = state | mask
            state = merged & ~(merged - ((state << 1) | 1))
    return state.bit_count()