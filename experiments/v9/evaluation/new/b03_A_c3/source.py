def longest_common_subsequence(X, Y, m, n):
    if not m or not n:
        return 0
    if m < n:
        X, Y, m, n = Y, X, n, m
    row = [0] * (n + 1)
    for i in range(m):
        c = X[i]
        diagonal = 0
        left = 0
        for j in range(1, n + 1):
            upper = row[j]
            if c == Y[j - 1]:
                value = diagonal + 1
            elif left > upper:
                value = left
            else:
                value = upper
            row[j] = value
            diagonal = upper
            left = value
    return row[n]