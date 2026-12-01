def longest_increasing_subsequence(arr):
    n = len(arr)
    if n == 0:
        return 0
    if all((arr[i] <= arr[i - 1] for i in range(1, n))):
        return 1
    ordered = sorted(set(arr))
    row = [0] * (len(ordered) + 1)
    for value in arr:
        diagonal = 0
        for j, target in enumerate(ordered, 1):
            previous = row[j]
            if value == target:
                row[j] = diagonal + 1
            elif row[j - 1] > row[j]:
                row[j] = row[j - 1]
            diagonal = previous
    return row[-1]
