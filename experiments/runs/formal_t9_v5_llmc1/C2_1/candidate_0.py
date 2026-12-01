from bisect import bisect_left


def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0

    ribbon = Y[:n]
    for period in range(1, n + 1):
        if ribbon[period:] + ribbon[:period] == ribbon:
            break

    positions = {}
    for index in range(period):
        positions.setdefault(ribbon[index], []).append(index)

    # ends[k] is the minimum number of Y characters consumed by
    # a common subsequence of length k.
    ends = [0]

    for x_index in range(m):
        occurrences = positions.get(X[x_index])
        if occurrences is None:
            continue

        for length in range(len(ends) - 1, -1, -1):
            consumed = ends[length]
            block_start = consumed - consumed % period
            offset = consumed % period
            occurrence_index = bisect_left(occurrences, offset)

            if occurrence_index == len(occurrences):
                next_end = block_start + period + occurrences[0] + 1
            else:
                next_end = block_start + occurrences[occurrence_index] + 1

            if next_end > n:
                continue

            target = length + 1
            if target == len(ends):
                ends.append(next_end)
            elif next_end < ends[target]:
                ends[target] = next_end

    return len(ends) - 1
