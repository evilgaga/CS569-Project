def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0
    a, b = (X[:m], Y[:n])
    if len(a) < len(b):
        a, b = (b, a)
    masks = {}
    for j, ch in enumerate(b):
        masks[ch] = masks.get(ch, 0) | 1 << j
    if not any((ch in masks for ch in a)):
        return 0
    state = 0
    for ch in a:
        merged = state | masks.get(ch, 0)
        shifted = state << 1 | 1
        state = merged & ~(merged - shifted)
    return bin(state).count('1')
