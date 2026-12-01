def longest_increasing_subsequence(arr):
    ranks = {value: index for index, value in enumerate(sorted(set(arr)))}
    row = 0
    for value in arr:
        matches = 1 << ranks[value]
        combined = row | matches
        shifted = (row << 1) | 1
        row = combined & ~(combined - shifted)
    return row.bit_count()
