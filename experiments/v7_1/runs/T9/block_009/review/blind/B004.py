def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0
    if m < n:
        X, Y = (Y, X)
        m, n = (n, m)
    masks = {}
    for j in range(n):
        c = Y[j]
        masks[c] = masks.get(c, 0) | 1 << j
    state = 0
    for i in range(m):
        matches = masks.get(X[i], 0)
        if matches:
            merged = state | matches
            shifted = state << 1 | 1
            state = merged & ~(merged - shifted)
    return state.bit_count()
