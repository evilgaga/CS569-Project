def min_cost(cost, m, n):
    totals = [0] * (n + 1)

    for i in range(m + 1):
        diagonal = 0
        for j in range(n + 1):
            above = totals[j]

            if i == 0 and j == 0:
                totals[j] = cost[i][j]
            elif i == 0:
                totals[j] = totals[j - 1] + cost[i][j]
            elif j == 0:
                totals[j] = above + cost[i][j]
            else:
                totals[j] = min(above, totals[j - 1], diagonal) + cost[i][j]

            diagonal = above

    return totals[n]
