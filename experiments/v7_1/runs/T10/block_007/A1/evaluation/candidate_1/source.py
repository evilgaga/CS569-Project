def longest_increasing_subsequence(arr):
    reference = sorted(set(arr))
    masks = {value: 1 << index for index, value in enumerate(reference)}
    frontier = 0
    for value in arr:
        matches = masks[value]
        combined = frontier | matches
        shifted = (frontier << 1) | 1
        frontier = combined & ~(combined - shifted)
    return frontier.bit_count()
