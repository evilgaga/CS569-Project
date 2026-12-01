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
        for candidate in combinations(a, length):
            start = 0
            for char in candidate:
                position = b.find(char, start)
                if position == -1:
                    break
                start = position + 1
            else:
                return length
    return 0
