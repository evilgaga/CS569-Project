from bisect import bisect_left


def longest_increasing_subsequence(arr):
    frontier = []
    for value in arr:
        index = bisect_left(frontier, value)
        if index == len(frontier):
            frontier.append(value)
        else:
            frontier[index] = value
    return len(frontier)
