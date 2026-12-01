def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0

    shorter, longer = X[:m], Y[:n]
    if m > n:
        shorter, longer = longer, shorter

    masks = {}
    for position, char in enumerate(shorter):
        masks[char] = masks.get(char, 0) | (1 << position)

    frontier = 0
    for char in longer:
        mask = masks.get(char, 0)
        if mask:
            combined = frontier | mask
            shifted = (frontier << 1) | 1
            frontier = combined & ~(combined - shifted)

    return frontier.bit_count()
