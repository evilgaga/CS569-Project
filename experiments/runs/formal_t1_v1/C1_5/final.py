import heapq


def small_nnum(list1, n):
    if n == 0:
        return []
    if n >= len(list1):
        return sorted(list1)
    if n == 1:
        return [min(list1)]

    retained = [-list1[i] for i in range(n)]
    heapq.heapify(retained)

    for i in range(n, len(list1)):
        value = list1[i]
        if value < -retained[0]:
            heapq.heapreplace(retained, -value)

    return sorted(-value for value in retained)
