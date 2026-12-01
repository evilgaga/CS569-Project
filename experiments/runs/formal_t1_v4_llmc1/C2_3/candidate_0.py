import heapq


def small_nnum(list1, n):
    k = min(n, len(list1))
    if k == 0:
        return []

    qualifiers = []
    for value in list1:
        if len(qualifiers) < k:
            heapq.heappush(qualifiers, -value)
        elif value < -qualifiers[0]:
            heapq.heapreplace(qualifiers, -value)

    return sorted(-value for value in qualifiers)
