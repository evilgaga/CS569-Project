def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0
    a, b = (X[:m], Y[:n])
    if set(a).isdisjoint(b):
        return 0
    if len(a) < len(b):
        a, b = (b, a)
    row = [0] * (len(b) + 1)
    for x in a:
        diagonal = 0
        for j, y in enumerate(b, 1):
            old = row[j]
            if x == y:
                row[j] = diagonal + 1
            elif row[j - 1] > row[j]:
                row[j] = row[j - 1]
            diagonal = old
    return row[-1]
