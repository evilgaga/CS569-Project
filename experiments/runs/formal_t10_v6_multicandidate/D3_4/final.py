from bisect import bisect_left


def longest_increasing_subsequence(arr):
    """Return the length of a longest strictly increasing subsequence."""
    endings = []

    for value in arr:
        position = bisect_left(endings, value)
        if position == len(endings):
            endings.append(value)
        else:
            endings[position] = value

    return len(endings)
