from itertools import combinations

def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0
    a, b = (X[:m], Y[:n])
    if set(a).isdisjoint(b):
        return 0
    if len(a) > len(b):
        a, b = (b, a)
    for length in range(len(a), 0, -1):
        for indices in combinations(range(len(a)), length):
            position = 0
            for index in indices:
                target = a[index]
                while position < len(b) and b[position] != target:
                    position += 1
                if position == len(b):
                    break
                position += 1
            else:
                return length
    return 0
