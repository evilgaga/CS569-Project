from heapq import nsmallest


def small_nnum(list1, n):
    if n == 0:
        return []
    return nsmallest(n, list1)
