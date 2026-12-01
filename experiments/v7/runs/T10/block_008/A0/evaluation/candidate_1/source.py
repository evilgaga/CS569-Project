def longest_increasing_subsequence(arr):
    if not arr:
        return 0
    if all(arr[i] <= arr[i - 1] for i in range(1, len(arr))):
        return 1
    masks = {value: 1 << i for i, value in enumerate(sorted(set(arr)))}
    row = 0
    for value in arr:
        x = row | masks[value]
        shifted = (row << 1) | 1
        row = x & ~(x - shifted)
    return bin(row).count('1')
