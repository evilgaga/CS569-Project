from bisect import bisect_left
from heapq import merge
from itertools import islice


def small_nnum(list1, n):
    if n == 0:
        return []

    tails = []
    piles = []

    for value in list1:
        position = bisect_left(tails, value)
        if position == len(tails):
            tails.append(value)
            piles.append([value])
        else:
            tails[position] = value
            piles[position].append(value)

    streams = (reversed(pile) for pile in piles)
    return list(islice(merge(*streams), min(n, len(list1))))
