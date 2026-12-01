def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0
    if m > n:
        X, Y = Y, X
        m, n = n, m
    row = [0] * (m + 1)
    for j in range(n):
        diagonal = 0
        ch = Y[j]
        for i in range(1, m + 1):
            upper = row[i]
            if X[i - 1] == ch:
                row[i] = diagonal + 1
            elif row[i - 1] > upper:
                row[i] = row[i - 1]
            diagonal = upper
    return row[m]
