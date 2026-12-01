def longest_increasing_subsequence(arr):
    n = len(arr)
    if n == 0:
        return 0

    depths = [1] * n
    longest = 1

    for i in range(n):
        value = arr[i]
        best_predecessor = 0

        for j in range(i):
            if arr[j] < value and depths[j] > best_predecessor:
                best_predecessor = depths[j]

        depths[i] = best_predecessor + 1
        if depths[i] > longest:
            longest = depths[i]

    return longest
