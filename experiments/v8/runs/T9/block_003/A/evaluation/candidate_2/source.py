def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0
    if n > m:
        X, Y = Y, X
        m, n = n, m
    row = [0] * (n + 1)
    prefix = Y[:n]
    for i in range(m):
        diagonal = 0
        left = 0
        c = X[i]
        for j, d in enumerate(prefix, 1):
            upper = row[j]
            if c == d:
                left = diagonal + 1
                row[j] = left
            elif left > upper:
                row[j] = left
            else:
                left = upper
            diagonal = upper
    return row[n]
