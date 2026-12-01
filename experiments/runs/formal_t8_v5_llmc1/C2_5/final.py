def min_cost(cost, m, n):
    totals = [0] * (n + 1)
    totals[0] = cost[0][0]

    for j in range(1, n + 1):
        totals[j] = totals[j - 1] + cost[0][j]

    for i in range(1, m + 1):
        diagonal = totals[0]
        totals[0] += cost[i][0]

        for j in range(1, n + 1):
            above = totals[j]
            totals[j] = cost[i][j] + min(
                above, totals[j - 1], diagonal
            )
            diagonal = above

    return totals[n]
