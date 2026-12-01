def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0

    if m <= n:
        indexed, scanned = X, Y
        width, scan_length = m, n
    else:
        indexed, scanned = Y, X
        width, scan_length = n, m

    masks = {}
    bit = 1
    for i in range(width):
        char = indexed[i]
        masks[char] = masks.get(char, 0) | bit
        bit <<= 1

    state = 0
    for i in range(scan_length):
        mask = masks.get(scanned[i], 0)
        if mask:
            combined = state | mask
            shifted = (state << 1) | 1
            state = combined & ~(combined - shifted)

    return state.bit_count()
