def longest_increasing_subsequence(arr):
    n = len(arr)
    if n == 0:
        return 0
    if all(arr[i] <= arr[i - 1] for i in range(1, n)):
        return 1

    lengths = [1] * n
    best = 1
    for i in range(n):
        for j in range(i):
            if arr[j] < arr[i]:
                lengths[i] = max(lengths[i], lengths[j] + 1)
        best = max(best, lengths[i])
    return best
