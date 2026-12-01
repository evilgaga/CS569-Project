def longest_common_subsequence(X, Y, m, n):
    if not m or not n:
        return 0
    a, b = X[:m], Y[:n]
    if m > n:
        a, b = b, a
    masks = {}
    for i, c in enumerate(a):
        masks[c] = masks.get(c, 0) | (1 << i)
    state = 0
    for c in b:
        mask = masks.get(c, 0)
        if mask:
            union = state | mask
            state = union & ~(union - ((state << 1) | 1))
    return state.bit_count()
