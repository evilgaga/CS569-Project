def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0
    if m > n:
        X, Y, m, n = Y, X, n, m
    masks = {}
    bit = 1
    for ch in X[:m]:
        masks[ch] = masks.get(ch, 0) | bit
        bit <<= 1
    state = 0
    for ch in Y[:n]:
        matches = masks.get(ch, 0)
        union = state | matches
        shifted = (state << 1) | 1
        state = union & ~(union - shifted)
    return state.bit_count()
