def longest_common_subsequence(X, Y, m, n):
    from bisect import bisect_left
    if not m or not n:
        return 0
    if m < n:
        X, Y, m, n = Y, X, n, m
    positions = {}
    for j in range(n):
        positions.setdefault(Y[j], []).append(j)
    frequencies = {}
    for i in range(m):
        c = X[i]
        frequencies[c] = frequencies.get(c, 0) + 1
    pairs = sum(count * len(positions.get(c, ()))
                for c, count in frequencies.items())
    if not pairs:
        return 0
    if pairs <= 2 * (m + n):
        tails = []
        for i in range(m):
            for p in reversed(positions.get(X[i], ())):
                k = bisect_left(tails, p)
                if k == len(tails):
                    tails.append(p)
                else:
                    tails[k] = p
        return len(tails)
    masks = {}
    for c, locations in positions.items():
        mask = 0
        for p in locations:
            mask |= 1 << p
        masks[c] = mask
    state = 0
    for i in range(m):
        mask = masks.get(X[i], 0)
        if mask:
            matches = state | mask
            state = matches & ~(matches - ((state << 1) | 1))
    return state.bit_count()