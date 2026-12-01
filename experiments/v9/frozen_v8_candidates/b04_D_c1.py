def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0
    if m < n:
        X, Y, m, n = Y, X, n, m
    a = X[:m]
    b = Y[:n]
    if set(b).isdisjoint(a):
        return 0
    row = [0] * (n + 1)
    for x in a:
        diagonal = 0
        left = 0
        for j, y in enumerate(b, 1):
            above = row[j]
            if x == y:
                value = diagonal + 1
            else:
                value = above if above > left else left
            row[j] = value
            diagonal = above
            left = value
    return row[n]
