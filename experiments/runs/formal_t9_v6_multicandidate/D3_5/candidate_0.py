def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0

    if m <= n:
        shorter, shorter_length = X, m
        longer, longer_length = Y, n
    else:
        shorter, shorter_length = Y, n
        longer, longer_length = X, m

    masks = {}
    bit = 1
    for i in range(shorter_length):
        char = shorter[i]
        masks[char] = masks.get(char, 0) | bit
        bit <<= 1

    state = 0
    for i in range(longer_length):
        mask = masks.get(longer[i], 0)
        if mask:
            union = state | mask
            shifted = (state << 1) | 1
            state = union & ~(union - shifted)

    return state.bit_count()
