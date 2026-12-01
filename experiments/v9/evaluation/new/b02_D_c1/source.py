def longest_common_subsequence(X, Y, m, n):
    if not m or not n:
        return 0
    if m > n:
        X, Y, m, n = Y, X, n, m
    masks = {}
    for i in range(m):
        c = X[i]
        masks[c] = masks.get(c, 0) | (1 << i)
    state = 0
    for j in range(n):
        mask = masks.get(Y[j], 0)
        if mask:
            union = state | mask
            state = union & ~(union - ((state << 1) | 1))
    return state.bit_count()