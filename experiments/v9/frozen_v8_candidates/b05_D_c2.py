def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0
    a, b = X[:m], Y[:n]
    if len(a) > len(b):
        a, b = b, a
    masks = {}
    for i, char in enumerate(a):
        masks[char] = masks.get(char, 0) | (1 << i)
    state = 0
    for char in b:
        mask = masks.get(char, 0)
        if mask:
            merged = state | mask
            state = merged & ~(merged - ((state << 1) | 1))
    return state.bit_count()
