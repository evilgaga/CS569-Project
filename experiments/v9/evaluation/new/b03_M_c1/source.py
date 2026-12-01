def longest_common_subsequence(X, Y, m, n):
    if not m or not n:
        return 0
    if m < n:
        X, Y, m, n = Y, X, n, m
    masks = {}
    bit = 1
    for j in range(n):
        c = Y[j]
        masks[c] = masks.get(c, 0) | bit
        bit <<= 1
    state = 0
    for i in range(m):
        mask = masks.get(X[i], 0)
        if mask:
            matches = state | mask
            state = matches & ~(matches - ((state << 1) | 1))
    return state.bit_count()