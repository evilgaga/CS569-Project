def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0
    a, b = X[:m], Y[:n]
    if set(a).isdisjoint(b):
        return 0
    if len(a) < len(b):
        a, b = b, a
    masks = {}
    for j, char in enumerate(b):
        masks[char] = masks.get(char, 0) | (1 << j)
    state = 0
    for char in a:
        matches = masks.get(char, 0)
        combined = state | matches
        state = combined & ~(combined - ((state << 1) | 1))
    return bin(state).count('1')
