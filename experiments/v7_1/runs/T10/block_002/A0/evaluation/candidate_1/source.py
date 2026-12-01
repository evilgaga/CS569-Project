def longest_increasing_subsequence(arr):
    if not arr:
        return 0
    if all(arr[i] <= arr[i - 1] for i in range(1, len(arr))):
        return 1

    ranks = {value: i for i, value in enumerate(sorted(set(arr)))}
    row = 0
    for value in arr:
        matches = 1 << ranks[value]
        combined = row | matches
        row = combined & ~(combined - ((row << 1) | 1))
    return row.bit_count()
