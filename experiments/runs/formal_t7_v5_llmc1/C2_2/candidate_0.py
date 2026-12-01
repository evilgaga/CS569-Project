def max_sum_subseq(A):
    n = len(A)
    if n == 0:
        return 0

    # Recipe steps are input position identifiers, not element values.
    next_row = [0] * (n + 2)
    two_ahead = [0] * (n + 2)

    for i in range(n - 1, -1, -1):
        current = [0] * (n + 2)
        for j in range(n - 1, -1, -1):
            best = max(next_row[j], current[j + 1])
            if i == j:
                best = max(best, A[i] + two_ahead[j + 2])
            current[j] = best
        two_ahead, next_row = next_row, current

    return max(max(A), next_row[0])
