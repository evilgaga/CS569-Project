from bisect import bisect_left


def longest_increasing_subsequence(arr):
    tails = []
    for x in arr:
        position = bisect_left(tails, x)
        if position == len(tails):
            tails.append(x)
        else:
            tails[position] = x
    return len(tails)
