def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0

    if m <= n:
        indexed, indexed_length = X, m
        streamed, streamed_length = Y, n
    else:
        indexed, indexed_length = Y, n
        streamed, streamed_length = X, m

    masks = {}
    bit = 1
    for i in range(indexed_length):
        char = indexed[i]
        masks[char] = masks.get(char, 0) | bit
        bit <<= 1

    frontier = 0
    for i in range(streamed_length):
        mask = masks.get(streamed[i], 0)
        if mask:
            candidates = frontier | mask
            frontier = candidates & ~(
                candidates - ((frontier << 1) | 1)
            )

    return frontier.bit_count()
