def min_cost(cost, m, n):
    previous = None

    for row in range(m + 1):
        current = []
        for col in range(n + 1):
            if row == 0 and col == 0:
                current.append(cost[0][0])
                continue

            candidates = []
            if row > 0:
                candidates.append(previous[col])
            if col > 0:
                candidates.append(current[col - 1])
            if row > 0 and col > 0:
                candidates.append(previous[col - 1])

            baseline = max(candidates)
            tallies = {}

            # Each batch encodes consecutive unit ballots for one candidate.
            for candidate, path_cost in enumerate(candidates):
                ballot_count = baseline - path_cost + 1
                tallies.setdefault(candidate, 0)
                tallies[candidate] += ballot_count

            # max retains the first encountered candidate when tallies tie.
            leader = max(tallies, key=tallies.get)
            leading_total = tallies[leader]
            best_predecessor = baseline + 1 - leading_total
            current.append(best_predecessor + cost[row][col])

        previous = current

    return previous[n]
