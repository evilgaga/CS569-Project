def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0
    if m < n:
        X, Y = Y, X
        m, n = n, m

    masks = {}
    bit = 1
    for j in range(n):
        ch = Y[j]
        masks[ch] = masks.get(ch, 0) | bit
        bit <<= 1

    state = 0
    for i in range(m):
        matches = masks.get(X[i], 0)
        union = state | matches
        state = union & ~(union - ((state << 1) | 1))
    return state.bit_count()
