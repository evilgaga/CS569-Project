import heapq


def small_nnum(list1, n):
    if n == 0:
        return []

    snapshot = list(list1)
    heapq.heapify(snapshot)
    return [heapq.heappop(snapshot) for _ in range(min(n, len(snapshot)))]
