def longest_common_subsequence(X, Y, m, n):
    from bisect import bisect_left
    from collections import Counter
    if not m or not n:
        return 0
    if m > n:
        X, Y, m, n = Y, X, n, m
    a, b = X[:m], Y[:n]
    positions = {}
    for i, c in enumerate(a):
        positions.setdefault(c, []).append(i)
    counts = Counter(b)
    matches = sum(len(ps) * counts.get(c, 0)
                  for c, ps in positions.items())
    if not matches:
        return 0
    if matches <= n:
        tails = []
        for c in b:
            for p in reversed(positions.get(c, ())):
                k = bisect_left(tails, p)
                if k == len(tails):
                    tails.append(p)
                else:
                    tails[k] = p
            if len(tails) == m:
                return m
        return len(tails)
    masks = {}
    for c, ps in positions.items():
        mask = 0
        for p in ps:
            mask |= 1 << p
        masks[c] = mask
    state = 0
    for c in b:
        mask = masks.get(c, 0)
        if mask:
            union = state | mask
            state = union & ~(union - ((state << 1) | 1))
    return state.bit_count()