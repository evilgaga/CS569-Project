def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0

    if m > n:
        X, Y = Y, X
        m, n = n, m

    masks = {}
    bit = 1
    for i in range(m):
        char = X[i]
        masks[char] = masks.get(char, 0) | bit
        bit <<= 1

    state = 0
    for j in range(n):
        mask = masks.get(Y[j], 0)
        if mask:
            combined = state | mask
            shifted = (state << 1) | 1
            state = combined & ~(combined - shifted)

    return state.bit_count()
