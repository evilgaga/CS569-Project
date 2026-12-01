def longest_increasing_subsequence(arr):
    lengths = [1] * len(arr)
    best = 0
    for i, value in enumerate(arr):
        current = 1
        for j in range(i):
            if arr[j] < value:
                candidate = lengths[j] + 1
                if candidate > current:
                    current = candidate
        lengths[i] = current
        if current > best:
            best = current
    return best
