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
        matches = masks.get(Y[j], 0)
        combined = state | matches
        state = combined & ~(combined - ((state << 1) | 1))

    return state.bit_count()
