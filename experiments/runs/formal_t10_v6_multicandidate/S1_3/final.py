from bisect import bisect_left


def longest_increasing_subsequence(arr):
    frontier = []
    for value in arr:
        position = bisect_left(frontier, value)
        if position == len(frontier):
            frontier.append(value)
        else:
            frontier[position] = value
    return len(frontier)
