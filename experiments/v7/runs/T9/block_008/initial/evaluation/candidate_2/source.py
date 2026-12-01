def longest_common_subsequence(X, Y, m, n):
    if m < n:
        X, Y, m, n = Y, X, n, m
    if n == 0:
        return 0
    masks = {}
    for j in range(n):
        char = Y[j]
        masks[char] = masks.get(char, 0) | (1 << j)
    state = 0
    for i in range(m):
        matches = masks.get(X[i], 0)
        combined = state | matches
        state = combined & ~(combined - ((state << 1) | 1))
    return bin(state).count('1')
