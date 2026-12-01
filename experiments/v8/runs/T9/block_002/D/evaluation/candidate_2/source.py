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
        left = 0
        for i in range(1, m + 1):
            above = row[i]
            if X[i - 1] == ch:
                value = diagonal + 1
            else:
                value = above if above >= left else left
            row[i] = value
            diagonal = above
            left = value
    return row[m]
