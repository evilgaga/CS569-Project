def longest_increasing_subsequence(arr):
    n = len(arr)
    lengths = [1] * n
    answer = 0
    for i in range(n):
        best = 1
        for j in range(i):
            if arr[j] < arr[i]:
                best = max(best, lengths[j] + 1)
        lengths[i] = best
        answer = max(answer, best)
    return answer
