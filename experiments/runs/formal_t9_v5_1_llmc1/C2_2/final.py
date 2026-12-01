def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0

    # Keep the dynamic-programming row on the shorter prefix.
    if n > m:
        X, Y = Y, X
        m, n = n, m

    row = [0] * (n + 1)

    for i in range(m):
        diagonal = 0
        for j in range(1, n + 1):
            above = row[j]
            lengths = [above, row[j - 1]]
            if X[i] == Y[j - 1]:
                lengths.append(diagonal + 1)

            tallies = {}
            for candidate, length in enumerate(lengths):
                for _ in range(length + 1):
                    tallies[candidate] = tallies.get(candidate, 0) + 1

            # Strict improvement preserves the earliest appearance on ties.
            winner = 0
            for candidate in tallies:
                if tallies[candidate] > tallies[winner]:
                    winner = candidate

            row[j] = tallies[winner] - 1
            diagonal = above

    return row[n]
