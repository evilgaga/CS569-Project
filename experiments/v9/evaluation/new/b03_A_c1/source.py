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
        matches = masks.get(X[i], 0)
        if matches:
            union = state | matches
            state = union & ~(union - ((state << 1) | 1))
    return state.bit_count()