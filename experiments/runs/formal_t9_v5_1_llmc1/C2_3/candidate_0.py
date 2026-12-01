def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0

    if n > m:
        X, Y = Y, X
        m, n = n, m

    previous = [0] * (n + 1)

    for i in range(1, m + 1):
        current = [0] * (n + 1)

        # Candidates: upper, left, matching diagonal.
        tallies = [0, 0, 0]
        first_arrival = [float("inf")] * 3
        arrival = 0

        for j in range(1, n + 1):
            targets = (
                previous[j],
                current[j - 1],
                previous[j - 1] + 1,
            )

            for candidate, target in enumerate(targets):
                while tallies[candidate] < target:
                    if tallies[candidate] == 0:
                        first_arrival[candidate] = arrival
                    tallies[candidate] += 1
                    arrival += 1

            eligible = (0, 1, 2) if X[i - 1] == Y[j - 1] else (0, 1)
            leader = max(
                eligible,
                key=lambda candidate: (
                    tallies[candidate],
                    -first_arrival[candidate],
                ),
            )
            current[j] = tallies[leader]

        previous = current

    return previous[n]
