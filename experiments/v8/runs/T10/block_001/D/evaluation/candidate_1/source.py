from bisect import bisect_left

def longest_increasing_subsequence(arr):
    n = len(arr)
    if n < 2:
        return n
    previous = arr[0]
    for i in range(1, n):
        value = arr[i]
        if value <= previous:
            break
        previous = value
    else:
        return n

    tails = []
    for value in arr:
        position = bisect_left(tails, value)
        if position == len(tails):
            tails.append(value)
        else:
            tails[position] = value
    return len(tails)
