def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0

    if n > m:
        X, Y = Y, X
        m, n = n, m

    dp = [0] * (n + 1)

    for i in range(m):
        diagonal = 0
        char = X[i]
        for j in range(1, n + 1):
            above = dp[j]
            if char == Y[j - 1]:
                dp[j] = diagonal + 1
            elif dp[j - 1] > above:
                dp[j] = dp[j - 1]
            diagonal = above

    return dp[n]
