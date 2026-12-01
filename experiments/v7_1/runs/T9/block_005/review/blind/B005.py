def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0
    a, b = (X[:m], Y[:n])
    if set(a).isdisjoint(b):
        return 0
    frontier = {1: 0}
    for d in range(m + n + 1):
        next_frontier = {}
        for k in range(-d, d + 1, 2):
            if k == -d or (k != d and frontier[k - 1] < frontier[k + 1]):
                x = frontier[k + 1]
            else:
                x = frontier[k - 1] + 1
            y = x - k
            while x < m and y < n and (a[x] == b[y]):
                x += 1
                y += 1
            if x >= m and y >= n:
                return (m + n - d) // 2
            next_frontier[k] = x
        frontier = next_frontier
    return 0
