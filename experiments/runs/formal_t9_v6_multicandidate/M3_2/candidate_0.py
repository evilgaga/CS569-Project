def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0

    if m <= n:
        columns, width = X, m
        rows, height = Y, n
    else:
        columns, width = Y, n
        rows, height = X, m

    masks = {}
    bit = 1
    for j in range(width):
        char = columns[j]
        masks[char] = masks.get(char, 0) | bit
        bit <<= 1

    frontier = 0
    for i in range(height):
        combined = frontier | masks.get(rows[i], 0)
        requests = (frontier << 1) | 1
        frontier = combined & ~(combined - requests)

    return frontier.bit_count()
