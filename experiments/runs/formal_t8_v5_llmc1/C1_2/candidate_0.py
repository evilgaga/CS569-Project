def min_cost(cost, m, n):
    dp = [0] * (n + 1)

    for i in range(m + 1):
        diagonal = 0
        for j in range(n + 1):
            above = dp[j]

            if i == 0 and j == 0:
                dp[j] = cost[i][j]
            elif i == 0:
                dp[j] = dp[j - 1] + cost[i][j]
            elif j == 0:
                dp[j] = above + cost[i][j]
            else:
                dp[j] = min(above, dp[j - 1], diagonal) + cost[i][j]

            diagonal = above

    return dp[n]
