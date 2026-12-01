def min_cost(cost, m, n):
    transposed = n > m
    height, width = (n + 1, m + 1) if transposed else (m + 1, n + 1)
    dp = [0] * width

    for i in range(height):
        diagonal = 0
        for j in range(width):
            above = dp[j]
            value = cost[j][i] if transposed else cost[i][j]

            if i == 0:
                dp[j] = value if j == 0 else dp[j - 1] + value
            elif j == 0:
                dp[j] = above + value
            else:
                dp[j] = min(above, dp[j - 1], diagonal) + value

            diagonal = above

    return dp[-1]
