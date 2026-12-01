import heapq


def small_nnum(list1, n):
    if n == 0 or not list1:
        return []
    if n >= len(list1):
        return sorted(list1)

    heap = [-list1[i] for i in range(n)]
    heapq.heapify(heap)

    for i in range(n, len(list1)):
        value = list1[i]
        if value < -heap[0]:
            heapq.heapreplace(heap, -value)

    return sorted(-value for value in heap)
