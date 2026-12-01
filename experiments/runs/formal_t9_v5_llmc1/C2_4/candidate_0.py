from collections import Counter


def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0

    # Keep the rolling dimension as small as possible.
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

            # Candidate IDs are registered in first-arrival order.
            tallies = Counter(dict.fromkeys(range(len(candidates)), 0))
            tallies.update(
                candidate_id
                for candidate_id, witness in enumerate(candidates)
                for _ in witness
            )

            # max retains the first encountered candidate on equal tallies.
            leader = max(tallies, key=tallies.__getitem__)
            current.append(candidates[leader])

        previous = current

    return len(previous[n])
