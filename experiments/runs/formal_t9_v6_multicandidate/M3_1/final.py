def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0

    if m <= n:
        packed, packed_len = X, m
        scanned, scanned_len = Y, n
    else:
        packed, packed_len = Y, n
        scanned, scanned_len = X, m

    masks = {}
    bit = 1
    for i in range(packed_len):
        char = packed[i]
        masks[char] = masks.get(char, 0) | bit
        bit <<= 1

    frontier = 0
    for i in range(scanned_len):
        mask = masks.get(scanned[i], 0)
        if mask:
            combined = frontier | mask
            shifted = (frontier << 1) | 1
            frontier = combined & ~(combined - shifted)

    return frontier.bit_count()
