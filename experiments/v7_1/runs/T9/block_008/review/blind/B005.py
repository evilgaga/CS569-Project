def longest_common_subsequence(X, Y, m, n):
    if m < n:
        X, Y, m, n = (Y, X, n, m)
    if n == 0:
        return 0
    row = [0] * (n + 1)
    for i in range(m):
        diagonal = 0
        char = X[i]
        for j in range(1, n + 1):
            above = row[j]
            if char == Y[j - 1]:
                row[j] = diagonal + 1
            elif row[j - 1] > above:
                row[j] = row[j - 1]
            diagonal = above
    return row[n]
