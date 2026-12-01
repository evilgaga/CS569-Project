def longest_increasing_subsequence(arr):
    n = len(arr)
    if n == 0:
        return 0
    if all((arr[i] <= arr[i - 1] for i in range(1, n))):
        return 1
    reference = sorted(set(arr))
    row = [0] * (len(reference) + 1)
    for value in arr:
        diagonal = 0
        for j, target in enumerate(reference, 1):
            above = row[j]
            if value == target:
                row[j] = diagonal + 1
            else:
                row[j] = max(row[j], row[j - 1])
            diagonal = above
    return row[-1]
