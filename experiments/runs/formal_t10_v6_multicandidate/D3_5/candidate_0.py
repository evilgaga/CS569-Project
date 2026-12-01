def longest_increasing_subsequence(arr):
    from bisect import bisect_left

    tails = []
    for value in arr:
        index = bisect_left(tails, value)
        if index == len(tails):
            tails.append(value)
        else:
            tails[index] = value

    return len(tails)
