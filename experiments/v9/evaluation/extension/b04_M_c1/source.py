def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0
    if n > m:
        X, Y = Y, X
        m, n = n, m

    alphabet = {Y[j] for j in range(n)}
    for i in range(m):
        if X[i] in alphabet:
            break
    else:
        return 0
    del alphabet

    row = [0] * (n + 1)
    for i in range(m):
        diagonal = 0
        char = X[i]
        for j in range(1, n + 1):
            upper = row[j]
            if char == Y[j - 1]:
                row[j] = diagonal + 1
            elif row[j - 1] > upper:
                row[j] = row[j - 1]
            diagonal = upper
    return row[n]