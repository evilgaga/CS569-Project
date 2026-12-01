def longest_increasing_subsequence(arr):
    n = len(arr)
    if n == 0:
        return 0
    if all((arr[i] <= arr[i - 1] for i in range(1, n))):
        return 1
    reference = sorted(set(arr))
    previous = [0] * (len(reference) + 1)
    for value in arr:
        current = [0] * (len(reference) + 1)
        for j, target in enumerate(reference, 1):
            if value == target:
                current[j] = previous[j - 1] + 1
            else:
                current[j] = max(previous[j], current[j - 1])
        previous = current
    return previous[-1]
