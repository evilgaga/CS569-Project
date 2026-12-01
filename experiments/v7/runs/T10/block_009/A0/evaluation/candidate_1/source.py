def longest_increasing_subsequence(arr):
    values = sorted(set(arr))
    ranks = {value: index for index, value in enumerate(values)}
    frontier = 0
    for value in arr:
        matches = 1 << ranks[value]
        combined = frontier | matches
        shifted = (frontier << 1) | 1
        frontier = combined & ~(combined - shifted)
    return frontier.bit_count()
