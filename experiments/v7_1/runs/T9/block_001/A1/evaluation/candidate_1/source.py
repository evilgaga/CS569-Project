def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0

    frontier = {1: 0}
    for edits in range(m + n + 1):
        for diagonal in range(-edits, edits + 1, 2):
            if diagonal == -edits or (
                diagonal != edits
                and frontier[diagonal - 1] < frontier[diagonal + 1]
            ):
                x = frontier[diagonal + 1]
            else:
                x = frontier[diagonal - 1] + 1
            y = x - diagonal

            while x < m and y < n and X[x] == Y[y]:
                x += 1
                y += 1

            frontier[diagonal] = x
            if x >= m and y >= n:
                return (m + n - edits) // 2

    return 0