def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0
    a, b = (X[:m], Y[:n])
    if set(a).isdisjoint(b):
        return 0
    if len(a) < len(b):
        a, b = (b, a)
    dp = [0] * (len(b) + 1)
    for x in a:
        diagonal = 0
        for j, y in enumerate(b, 1):
            above = dp[j]
            if x == y:
                dp[j] = diagonal + 1
            elif dp[j - 1] > above:
                dp[j] = dp[j - 1]
            diagonal = above
    return dp[-1]
