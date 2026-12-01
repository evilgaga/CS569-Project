def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0

    if n > m:
        X, Y = Y, X
        m, n = n, m

    previous = [0] * (n + 1)
    current = [0] * (n + 1)

    for i in range(m):
        current[0] = 0
        char = X[i]
        for j in range(1, n + 1):
            if char == Y[j - 1]:
                current[j] = previous[j - 1] + 1
            else:
                upper = previous[j]
                left = current[j - 1]
                current[j] = upper if upper >= left else left
        previous, current = current, previous

    return previous[n]
