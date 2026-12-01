def longest_increasing_subsequence(arr):
    masks = {
        value: 1 << index
        for index, value in enumerate(sorted(set(arr)))
    }
    row = 0
    for value in arr:
        matches = row | masks[value]
        shifted = (row << 1) | 1
        row = matches & ~(matches - shifted)
    return row.bit_count()
