def min_cost(cost, m, n):
    def qualify(arrivals):
        qualifiers = []
        for arrival in arrivals:
            if not qualifiers:
                qualifiers.append(arrival)
            elif arrival < qualifiers[0]:
                qualifiers[0] = arrival
        # With one place, the qualifiers are already increasingly ordered.
        return qualifiers[0]

    previous = None

    for i in range(m + 1):
        current = []
        for j in range(n + 1):
            if i == 0 and j == 0:
                current.append(cost[0][0])
                continue

            def arrivals():
                cell_cost = cost[i][j]
                if i > 0:
                    yield previous[j] + cell_cost
                if j > 0:
                    yield current[j - 1] + cell_cost
                if i > 0 and j > 0:
                    yield previous[j - 1] + cell_cost

            current.append(qualify(arrivals()))

        previous = current

    return previous[n]
