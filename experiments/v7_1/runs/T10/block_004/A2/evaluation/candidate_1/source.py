def longest_increasing_subsequence(arr):
    values = sorted(set(arr))
    masks = {value: 1 << i for i, value in enumerate(values)}
    row = 0
    for value in arr:
        matches = row | masks[value]
        shifted = (row << 1) | 1
        row = matches & ~(matches - shifted)
    return row.bit_count()
