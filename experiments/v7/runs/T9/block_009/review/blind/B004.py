def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0
    if m < n:
        X, Y = (Y, X)
        m, n = (n, m)
    alphabet = {Y[j] for j in range(n)}
    if not any((X[i] in alphabet for i in range(m))):
        return 0
    row = [0] * (n + 1)
    for i in range(m):
        diagonal = 0
        for j in range(1, n + 1):
            above = row[j]
            if X[i] == Y[j - 1]:
                row[j] = diagonal + 1
            elif row[j - 1] > above:
                row[j] = row[j - 1]
            diagonal = above
    return row[n]
