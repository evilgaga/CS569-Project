from bisect import bisect_left

def longest_increasing_subsequence(arr):
    tails = []
    for x in arr:
        if not tails:
            tails.append(x)
        elif x <= tails[0]:
            tails[0] = x
        elif x > tails[-1]:
            tails.append(x)
        else:
            tails[bisect_left(tails, x)] = x
    return len(tails)
