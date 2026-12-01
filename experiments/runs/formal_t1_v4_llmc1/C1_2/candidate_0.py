import heapq


def small_nnum(list1, n):
    if n == 0:
        return []

    pending = list1.copy()
    heapq.heapify(pending)
    return [heapq.heappop(pending) for _ in range(min(n, len(pending)))]
