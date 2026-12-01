def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0

    if m <= n:
        indexed, width = X, m
        streamed, length = Y, n
    else:
        indexed, width = Y, n
        streamed, length = X, m

    masks = {}
    bit = 1
    for i in range(width):
        char = indexed[i]
        masks[char] = masks.get(char, 0) | bit
        bit <<= 1

    frontier = 0
    for i in range(length):
        matches = masks.get(streamed[i], 0)
        if matches:
            union = frontier | matches
            shifted = (frontier << 1) | 1
            frontier = union & ~(union - shifted)

    return frontier.bit_count()
