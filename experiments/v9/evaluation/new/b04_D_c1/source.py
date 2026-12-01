def longest_common_subsequence(X, Y, m, n):
    if not m or not n:
        return 0
    a, b = X[:m], Y[:n]
    if len(a) < len(b):
        a, b = b, a
    masks = {}
    for i, c in enumerate(b):
        masks[c] = masks.get(c, 0) | (1 << i)
    state = 0
    for c in a:
        mask = masks.get(c, 0)
        if mask:
            merged = state | mask
            state = merged & ~(merged - ((state << 1) | 1))
    return state.bit_count()