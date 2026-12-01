def longest_increasing_subsequence(arr):
    lengths = [1] * len(arr)
    answer = 0
    for i, value in enumerate(arr):
        best = 1
        for j in range(i):
            if arr[j] < value:
                candidate = lengths[j] + 1
                if candidate > best:
                    best = candidate
        lengths[i] = best
        if best > answer:
            answer = best
    return answer
