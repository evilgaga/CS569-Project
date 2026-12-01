def longest_common_subsequence(X, Y, m, n):
    if not m or not n:
        return 0
    if n > m:
        X, Y, m, n = Y, X, n, m
    row = [0] * (n + 1)
    for i in range(m):
        diagonal = 0
        left = 0
        c = X[i]
        for j in range(1, n + 1):
            upper = row[j]
            if c == Y[j - 1]:
                value = diagonal + 1
            else:
                value = left if left > upper else upper
            row[j] = value
            diagonal = upper
            left = value
    return row[n]