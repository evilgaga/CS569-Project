from bisect import bisect_left

def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0
    a, b = (X[:m], Y[:n])
    if len(a) < len(b):
        a, b = (b, a)
    positions = {}
    for j, char in enumerate(b):
        positions.setdefault(char, []).append(j)
    tails = []
    for char in a:
        for j in reversed(positions.get(char, ())):
            k = bisect_left(tails, j)
            if k == len(tails):
                tails.append(j)
            else:
                tails[k] = j
    return len(tails)
