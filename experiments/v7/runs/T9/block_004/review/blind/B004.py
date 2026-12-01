def longest_common_subsequence(X, Y, m, n):
    from itertools import combinations
    if m == 0 or n == 0:
        return 0
    a, b = (X[:m], Y[:n])
    common = set(a) & set(b)
    if not common:
        return 0
    a = ''.join((ch for ch in a if ch in common))
    b = ''.join((ch for ch in b if ch in common))
    if len(a) > len(b):
        a, b = (b, a)
    for length in range(len(a), 0, -1):
        for indices in combinations(range(len(a)), length):
            matched = 0
            for ch in b:
                if ch == a[indices[matched]]:
                    matched += 1
                    if matched == length:
                        return length
    return 0
