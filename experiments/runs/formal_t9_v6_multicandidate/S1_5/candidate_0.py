from bisect import bisect_left


def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0

    if m <= n:
        indexed, indexed_length = X, m
        scanned, scanned_length = Y, n
    else:
        indexed, indexed_length = Y, n
        scanned, scanned_length = X, m

    positions = {}
    for i in range(indexed_length):
        char = indexed[i]
        if char not in positions:
            positions[char] = []
        positions[char].append(i)

    endpoints = []
    for i in range(scanned_length):
        matches = positions.get(scanned[i])
        if matches is None:
            continue
        for position in reversed(matches):
            slot = bisect_left(endpoints, position)
            if slot == len(endpoints):
                endpoints.append(position)
            else:
                endpoints[slot] = position

    return len(endpoints)
