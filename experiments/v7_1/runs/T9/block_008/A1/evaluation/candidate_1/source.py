def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0

    x = 0
    while x < m and x < n and X[x] == Y[x]:
        x += 1
    if x == m and x == n:
        return x
    frontier = {0: x}

    for distance in range(1, m + n + 1):
        next_frontier = {}
        for diagonal in range(-distance, distance + 1, 2):
            best = -1

            previous_x = frontier.get(diagonal - 1)
            if previous_x is not None and previous_x < m:
                best = previous_x + 1

            previous_x = frontier.get(diagonal + 1)
            if previous_x is not None:
                previous_y = previous_x - (diagonal + 1)
                if previous_y < n and previous_x > best:
                    best = previous_x

            if best < 0:
                continue

            x = best
            y = x - diagonal
            while x < m and y < n and X[x] == Y[y]:
                x += 1
                y += 1

            if x == m and y == n:
                return (m + n - distance) // 2
            next_frontier[diagonal] = x

        frontier = next_frontier

    return 0
