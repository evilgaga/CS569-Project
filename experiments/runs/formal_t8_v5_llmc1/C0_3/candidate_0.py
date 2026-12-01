def min_cost(cost, m, n):
    transposed = n > m
    rows, cols = (n + 1, m + 1) if transposed else (m + 1, n + 1)

    dp = [0] * cols
    dp[0] = cost[0][0]

    for j in range(1, cols):
        value = cost[j][0] if transposed else cost[0][j]
        dp[j] = dp[j - 1] + value

    for i in range(1, rows):
        diagonal = dp[0]
        dp[0] += cost[0][i] if transposed else cost[i][0]

        for j in range(1, cols):
            above = dp[j]
            value = cost[j][i] if transposed else cost[i][j]
            dp[j] = value + min(above, dp[j - 1], diagonal)
            diagonal = above

    return dp[-1]
