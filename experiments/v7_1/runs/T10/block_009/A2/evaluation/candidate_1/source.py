def longest_increasing_subsequence(arr):
    values = sorted(set(arr))
    masks = {value: 1 << index for index, value in enumerate(values)}
    frontier = 0
    for value in arr:
        matches = masks[value]
        merged = frontier | matches
        shifted = (frontier << 1) | 1
        frontier = merged & ~(merged - shifted)
    return bin(frontier).count('1')
