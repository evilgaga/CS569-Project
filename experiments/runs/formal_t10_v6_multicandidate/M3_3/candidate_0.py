from bisect import bisect_left


def longest_increasing_subsequence(arr):
    tails = []
    for value in arr:
        position = bisect_left(tails, value)
        if position == len(tails):
            tails.append(value)
        else:
            tails[position] = value
    return len(tails)
