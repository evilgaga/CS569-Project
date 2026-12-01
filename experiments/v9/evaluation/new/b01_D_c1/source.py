def longest_common_subsequence(X, Y, m, n):
    if not m or not n:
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
        mask = masks.get(ch, 0)
        if mask:
            merged = state | mask
            state = merged & ~(merged - ((state << 1) | 1))
    return state.bit_count()