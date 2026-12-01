from bisect import bisect_left

def longest_increasing_subsequence(arr):
    n = len(arr)
    for i in range(1, n):
        if arr[i - 1] >= arr[i]:
            break
    else:
        return n

    tails = []
    for value in arr:
        pos = bisect_left(tails, value)
        if pos == len(tails):
            tails.append(value)
        else:
            tails[pos] = value
    return len(tails)
