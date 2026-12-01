from bisect import bisect_left


def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0
    positions = {}
    for j in range(n):
        char = Y[j]
        positions.setdefault(char, []).append(j)
    tails = []
    for i in range(m):
        for j in reversed(positions.get(X[i], ())):
            k = bisect_left(tails, j)
            if k == len(tails):
                tails.append(j)
            else:
                tails[k] = j
    return len(tails)
