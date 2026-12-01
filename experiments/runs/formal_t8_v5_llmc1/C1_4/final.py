def min_cost(cost, m, n):
    best = [0] * (n + 1)
    best[0] = cost[0][0]

    for j in range(1, n + 1):
        best[j] = best[j - 1] + cost[0][j]

    for i in range(1, m + 1):
        upper_left = best[0]
        best[0] += cost[i][0]

        for j in range(1, n + 1):
            above = best[j]
            best[j] = cost[i][j] + min(above, best[j - 1], upper_left)
            upper_left = above

    return best[n]
