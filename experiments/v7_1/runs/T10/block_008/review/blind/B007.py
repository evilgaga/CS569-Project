def longest_increasing_subsequence(arr):
    n = len(arr)
    if n == 0:
        return 0
    if all((arr[i] <= arr[i - 1] for i in range(1, n))):
        return 1
    target = sorted(set(arr))
    m = len(target)
    row = [0] * (m + 1)
    for value in arr:
        diagonal = 0
        for j in range(1, m + 1):
            previous = row[j]
            if value == target[j - 1]:
                row[j] = diagonal + 1
            else:
                row[j] = max(row[j], row[j - 1])
            diagonal = previous
    return row[m]
