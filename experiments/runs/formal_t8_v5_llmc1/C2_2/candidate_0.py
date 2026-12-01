def min_cost(cost, m, n):
    lower = 0
    upper = 0
    for i in range(m + 1):
        for j in range(n + 1):
            value = cost[i][j]
            if value < 0:
                lower += value
            else:
                upper += value

    def feasible(limit):
        remaining = [0] * (n + 1)

        for i in range(m + 1):
            diagonal = 0
            for j in range(n + 1):
                above = remaining[j]

                if i == 0 and j == 0:
                    budget = limit
                elif i == 0:
                    budget = remaining[j - 1]
                elif j == 0:
                    budget = above
                else:
                    budget = max(above, remaining[j - 1], diagonal)

                remaining[j] = budget - cost[i][j]
                diagonal = above

        return remaining[n] >= 0

    while lower < upper:
        middle = (lower + upper) // 2
        if feasible(middle):
            upper = middle
        else:
            lower = middle + 1

    return lower
