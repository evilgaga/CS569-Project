def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0

    if m <= n:
        shorter, longer = X, Y
        short_len, long_len = m, n
    else:
        shorter, longer = Y, X
        short_len, long_len = n, m

    masks = {}
    bit = 1
    for i in range(short_len):
        char = shorter[i]
        masks[char] = masks.get(char, 0) | bit
        bit <<= 1

    frontier = 0
    for i in range(long_len):
        matches = masks.get(longer[i], 0)
        if matches:
            candidates = frontier | matches
            boundaries = (frontier << 1) | 1
            frontier = candidates & ~(candidates - boundaries)

    return frontier.bit_count()
