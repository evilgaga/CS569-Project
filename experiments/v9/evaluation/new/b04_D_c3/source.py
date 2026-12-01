def longest_common_subsequence(X, Y, m, n):
    if not m or not n:
        return 0
    a, b = X[:m], Y[:n]
    if len(a) < len(b):
        a, b = b, a
    positions = {}
    for i, c in enumerate(b):
        positions.setdefault(c, []).append(i)
    pairs = sum(len(positions.get(c, ())) for c in a)
    if not pairs:
        return 0
    packed_work = len(a) * ((len(b) + 29) // 30)
    if 4 * pairs <= packed_work:
        from bisect import bisect_left
        tails = []
        for c in a:
            for p in reversed(positions.get(c, ())):
                k = bisect_left(tails, p)
                if k == len(tails):
                    tails.append(p)
                else:
                    tails[k] = p
        return len(tails)
    masks = {}
    for c, indices in positions.items():
        mask = 0
        for i in indices:
            mask |= 1 << i
        masks[c] = mask
    state = 0
    for c in a:
        mask = masks.get(c, 0)
        if mask:
            merged = state | mask
            state = merged & ~(merged - ((state << 1) | 1))
    return state.bit_count()