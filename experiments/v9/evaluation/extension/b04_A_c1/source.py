def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0
    a, b = X[:m], Y[:n]
    if len(a) < len(b):
        a, b = b, a
    alphabet = set(b)
    if alphabet.isdisjoint(a):
        return 0
    del alphabet
    row = [0] * (len(b) + 1)
    for x in a:
        diagonal = 0
        left = 0
        for j, y in enumerate(b, 1):
            upper = row[j]
            if x == y:
                value = diagonal + 1
            elif left > upper:
                value = left
            else:
                value = upper
            row[j] = value
            diagonal = upper
            left = value
    return row[-1]