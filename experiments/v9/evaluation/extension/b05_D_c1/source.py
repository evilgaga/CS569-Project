def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0
    a, b = X[:m], Y[:n]
    if set(a).isdisjoint(set(b)):
        return 0
    if len(a) > len(b):
        a, b = b, a
    row = [0] * (len(a) + 1)
    for cb in b:
        diagonal = 0
        for j, ca in enumerate(a, 1):
            above = row[j]
            if ca == cb:
                row[j] = diagonal + 1
            elif row[j - 1] > above:
                row[j] = row[j - 1]
            diagonal = above
    return row[-1]
