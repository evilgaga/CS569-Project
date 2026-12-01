def longest_increasing_subsequence(arr):
    values = sorted(set(arr))
    masks = {value: 1 << index for index, value in enumerate(values)}
    row = 0
    for value in arr:
        matches = masks[value] | row
        shifted = (row << 1) | 1
        row = matches & ~(matches - shifted)
    return row.bit_count()
