def longest_common_subsequence(X, Y, m, n):
    from bisect import bisect_left

    if m == 0 or n == 0:
        return 0
    if n > m:
        X, Y = Y, X
        m, n = n, m

    positions = {}
    for j in range(n):
        char = Y[j]
        if char in positions:
            positions[char].append(j)
        else:
            positions[char] = [j]

    endpoints = []
    for i in range(m):
        for position in reversed(positions.get(X[i], ())):
            index = bisect_left(endpoints, position)
            if index == len(endpoints):
                endpoints.append(position)
            else:
                endpoints[index] = position
    return len(endpoints)