def longest_common_subsequence(X, Y, m, n):
    if not m or not n:
        return 0
    if m < n:
        X, Y, m, n = Y, X, n, m
    a, b = X[:m], Y[:n]
    row = [0] * (n + 1)
    for c in a:
        diagonal = 0
        left = 0
        for j, d in enumerate(b, 1):
            upper = row[j]
            if c == d:
                value = diagonal + 1
            else:
                value = left if left > upper else upper
            row[j] = value
            diagonal = upper
            left = value
    return row[n]