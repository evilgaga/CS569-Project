def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0

    if n > m:
        X, Y = Y, X
        m, n = n, m

    previous = [""] * (n + 1)

    for i in range(1, m + 1):
        current = [""]
        for j in range(1, n + 1):
            candidates = [previous[j], current[j - 1]]
            if X[i - 1] == Y[j - 1]:
                candidates.append(previous[j - 1] + X[i - 1])

            tallies = [0] * len(candidates)
            for candidate_id, witness in enumerate(candidates):
                for character in witness:
                    tallies[candidate_id] += 1

            leader = 0
            for candidate_id in range(1, len(candidates)):
                if tallies[candidate_id] > tallies[leader]:
                    leader = candidate_id

            current.append(candidates[leader])

        previous = current

    return len(previous[n])
