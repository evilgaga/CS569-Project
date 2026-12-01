from bisect import bisect_left

def longest_increasing_subsequence(arr):
    tails = []
    for x in arr:
        p = bisect_left(tails, x)
        if p == len(tails):
            tails.append(x)
        else:
            tails[p] = x
    return len(tails)
