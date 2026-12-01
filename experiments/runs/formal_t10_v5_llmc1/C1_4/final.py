from bisect import bisect_left


def longest_increasing_subsequence(arr):
    tops = []
    for value in arr:
        position = bisect_left(tops, value)
        if position == len(tops):
            tops.append(value)
        else:
            tops[position] = value
    return len(tops)
