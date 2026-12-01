from bisect import bisect_left


def longest_increasing_subsequence(arr):
    tops = []
    for value in arr:
        index = bisect_left(tops, value)
        if index == len(tops):
            tops.append(value)
        else:
            tops[index] = value
    return len(tops)
