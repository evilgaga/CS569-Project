from bisect import bisect_left


def longest_increasing_subsequence(arr):
    tails = []
    for x in arr:
        if not tails or x > tails[-1]:
            tails.append(x)
        else:
            tails[bisect_left(tails, x)] = x
    return len(tails)
