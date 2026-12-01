from itertools import combinations

def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0
    a = X[:m]
    b = Y[:n]
    common = set(a) & set(b)
    if not common:
        return 0
    a = ''.join((c for c in a if c in common))
    b = ''.join((c for c in b if c in common))
    if len(a) > len(b):
        a, b = (b, a)
    for length in range(len(a), 0, -1):
        for indices in combinations(range(len(a)), length):
            position = 0
            for index in indices:
                position = b.find(a[index], position)
                if position == -1:
                    break
                position += 1
            else:
                return length
    return 0
