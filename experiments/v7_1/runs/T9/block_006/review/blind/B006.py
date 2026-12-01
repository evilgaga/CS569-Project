def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0
    if m < n:
        X, Y = (Y, X)
        m, n = (n, m)
    masks = {}
    for j in range(n):
        ch = Y[j]
        masks[ch] = masks.get(ch, 0) | 1 << j
    state = 0
    for i in range(m):
        matches = masks.get(X[i], 0)
        combined = state | matches
        state = combined & ~(combined - (state << 1 | 1))
    return state.bit_count()
