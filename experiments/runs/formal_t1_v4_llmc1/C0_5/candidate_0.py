from heapq import nsmallest


def small_nnum(list1, n):
    if n == 0:
        return []
    if n >= len(list1):
        return sorted(list1)
    return nsmallest(n, list1)
