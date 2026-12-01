from bisect import bisect_left


def longest_common_subsequence(X, Y, m, n):
    if m < n:
        X, Y, m, n = Y, X, n, m
    if n == 0:
        return 0
    positions = {}
    for j in range(n):
        positions.setdefault(Y[j], []).append(j)
    tails = []
    for i in range(m):
        for position in reversed(positions.get(X[i], ())):
            index = bisect_left(tails, position)
            if index == len(tails):
                tails.append(position)
            else:
                tails[index] = position
    return len(tails)
