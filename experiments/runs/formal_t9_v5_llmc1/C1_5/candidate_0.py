def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0

    if n > m:
        X, Y = Y, X
        m, n = n, m

    dp = [0] * (n + 1)

    for i in range(m - 1, -1, -1):
        diagonal = 0
        for j in range(n - 1, -1, -1):
            below = dp[j]
            best = max(below, dp[j + 1])
            if X[i] == Y[j]:
                best = max(best, 1 + diagonal)
            dp[j] = best
            diagonal = below

    return dp[0]
