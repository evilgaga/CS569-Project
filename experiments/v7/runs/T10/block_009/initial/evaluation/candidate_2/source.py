def longest_increasing_subsequence(arr):
    lengths = [1] * len(arr)
    best = 0
    for i, value in enumerate(arr):
        current = 1
        for j in range(i):
            if arr[j] < value:
                current = max(current, lengths[j] + 1)
        lengths[i] = current
        best = max(best, current)
    return best
