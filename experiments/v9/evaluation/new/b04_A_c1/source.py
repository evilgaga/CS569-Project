def longest_common_subsequence(X, Y, m, n):
    if not m or not n:
        return 0
    if m < n:
        X, Y, m, n = Y, X, n, m
    masks = {}
    for j, c in enumerate(Y[:n]):
        masks[c] = masks.get(c, 0) | (1 << j)
    state = 0
    for c in X[:m]:
        matches = masks.get(c, 0)
        if matches:
            merged = state | matches
            state = merged & ~(merged - ((state << 1) | 1))
    return state.bit_count()