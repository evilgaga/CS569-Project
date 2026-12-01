def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0
    a, b = (X[:m], Y[:n])
    if set(a).isdisjoint(b):
        return 0
    frontier = {1: 0}
    for distance in range(m + n + 1):
        next_frontier = {}
        for diagonal in range(-distance, distance + 1, 2):
            if diagonal == -distance:
                x = frontier[diagonal + 1]
            elif diagonal == distance:
                x = frontier[diagonal - 1] + 1
            elif frontier[diagonal - 1] < frontier[diagonal + 1]:
                x = frontier[diagonal + 1]
            else:
                x = frontier[diagonal - 1] + 1
            y = x - diagonal
            while x < m and y < n and (a[x] == b[y]):
                x += 1
                y += 1
            if x >= m and y >= n:
                return (m + n - distance) // 2
            next_frontier[diagonal] = x
        frontier = next_frontier
    return 0
