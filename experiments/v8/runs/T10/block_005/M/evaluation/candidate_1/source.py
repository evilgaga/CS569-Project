from bisect import bisect_left


def longest_increasing_subsequence(arr):
    if not arr:
        return 0

    tails = [arr[0]]
    for i in range(1, len(arr)):
        x = arr[i]
        if x <= tails[0]:
            tails[0] = x
        elif x > tails[-1]:
            tails.append(x)
        else:
            tails[bisect_left(tails, x)] = x
    return len(tails)
