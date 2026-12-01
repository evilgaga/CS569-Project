import heapq


def small_nnum(list1, n):
    if n == 0 or not list1:
        return []
    if n >= len(list1):
        return sorted(list1)

    values = iter(list1)
    heap = [-next(values) for _ in range(n)]
    heapq.heapify(heap)

    for value in values:
        if value < -heap[0]:
            heapq.heapreplace(heap, -value)

    return sorted(-value for value in heap)
