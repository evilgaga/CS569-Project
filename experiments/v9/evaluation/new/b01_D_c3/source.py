def longest_common_subsequence(X, Y, m, n):
    if not m or not n:
        return 0
    if m > n:
        X, Y, m, n = Y, X, n, m
    shorter = X[:m]
    row = [0] * (m + 1)
    for ch in Y[:n]:
        diagonal = 0
        left = 0
        for j, other in enumerate(shorter, 1):
            above = row[j]
            if ch == other:
                left = diagonal + 1
            elif above > left:
                left = above
            row[j] = left
            diagonal = above
    return row[m]