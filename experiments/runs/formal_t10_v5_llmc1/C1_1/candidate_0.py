from bisect import bisect_left


def longest_increasing_subsequence(arr):
    tops = []
    for key in arr:
        position = bisect_left(tops, key)
        if position == len(tops):
            tops.append(key)
        else:
            tops[position] = key
    return len(tops)
