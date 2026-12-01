def longest_increasing_subsequence(arr):
    n = len(arr)
    if n == 0:
        return 0
    lengths = [1] * n
    answer = 1
    for i in range(n):
        best = 1
        for j in range(i):
            if arr[j] < arr[i]:
                candidate = lengths[j] + 1
                if candidate > best:
                    best = candidate
        lengths[i] = best
        if best > answer:
            answer = best
    return answer
