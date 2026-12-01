def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0
    if n > m:
        X, Y = Y, X
        m, n = n, m
    masks = {}
    for j in range(n):
        c = Y[j]
        masks[c] = masks.get(c, 0) | (1 << j)
    state = 0
    for i in range(m):
        matches = masks.get(X[i], 0)
        combined = state | matches
        shifted = (state << 1) | 1
        state = combined & ~(combined - shifted)
    return state.bit_count()
