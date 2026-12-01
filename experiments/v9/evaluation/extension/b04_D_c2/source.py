def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0
    if m < n:
        X, Y, m, n = Y, X, n, m
    a = X[:m]
    b = Y[:n]
    if set(b).isdisjoint(a):
        return 0
    masks = {}
    for j, ch in enumerate(b):
        masks[ch] = masks.get(ch, 0) | (1 << j)
    state = 0
    for ch in a:
        matches = masks.get(ch, 0)
        combined = state | matches
        state = combined & ~(combined - ((state << 1) | 1))
    return bin(state).count('1')
