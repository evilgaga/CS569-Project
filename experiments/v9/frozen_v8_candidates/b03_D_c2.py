def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0
    if m > n:
        X, Y, m, n = Y, X, n, m
    shorter = X[:m]
    row = [0] * (m + 1)
    for ch in Y[:n]:
        diagonal = 0
        for j, other in enumerate(shorter, 1):
            above = row[j]
            if ch == other:
                row[j] = diagonal + 1
            elif row[j - 1] > above:
                row[j] = row[j - 1]
            diagonal = above
    return row[m]
