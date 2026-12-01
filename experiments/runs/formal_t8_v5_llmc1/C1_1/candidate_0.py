def min_cost(cost, m, n):
    dp = [0] * (n + 1)
    dp[0] = cost[0][0]

    for j in range(1, n + 1):
        dp[j] = dp[j - 1] + cost[0][j]

    for i in range(1, m + 1):
        diagonal = dp[0]
        dp[0] += cost[i][0]
        for j in range(1, n + 1):
            above = dp[j]
            dp[j] = cost[i][j] + min(above, dp[j - 1], diagonal)
            diagonal = above

    return dp[n]
