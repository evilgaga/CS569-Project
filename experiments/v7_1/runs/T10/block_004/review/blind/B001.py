from bisect import bisect_left

def longest_increasing_subsequence(arr):
    tails = []
    for value in arr:
        if not tails or value > tails[-1]:
            tails.append(value)
        else:
            tails[bisect_left(tails, value)] = value
    return len(tails)
