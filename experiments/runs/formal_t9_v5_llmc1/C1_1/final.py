def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0

    if n > m:
        X, Y = Y, X
        m, n = n, m

    below = [0] * (n + 1)

    for i in range(m - 1, -1, -1):
        current = [0] * (n + 1)
        for j in range(n - 1, -1, -1):
            best = max(below[j], current[j + 1])
            if X[i] == Y[j]:
                best = max(best, 1 + below[j + 1])
            current[j] = best
        below = current

    return below[0]
