def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0
    a, b = X[:m], Y[:n]
    if set(a).isdisjoint(b):
        return 0
    frontier = {1: 0}
    for distance in range(m + n + 1):
        next_frontier = {}
        for diagonal in range(-distance, distance + 1, 2):
            if diagonal == -distance or (
                diagonal != distance
                and frontier[diagonal - 1] < frontier[diagonal + 1]
            ):
                i = frontier[diagonal + 1]
            else:
                i = frontier[diagonal - 1] + 1
            j = i - diagonal
            while i < m and j < n and a[i] == b[j]:
                i += 1
                j += 1
            if i >= m and j >= n:
                return (m + n - distance) // 2
            next_frontier[diagonal] = i
        frontier = next_frontier
    return 0
