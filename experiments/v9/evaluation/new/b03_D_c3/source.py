def longest_common_subsequence(X, Y, m, n):
    from bisect import bisect_left
    if not m or not n:
        return 0
    a, b = X[:m], Y[:n]
    if len(a) > len(b):
        a, b = b, a
    positions = {}
    for i, ch in enumerate(a):
        positions.setdefault(ch, []).append(i)
    matches = 0
    for ch in b:
        matches += len(positions.get(ch, ()))
    if not matches:
        return 0
    if matches * len(a).bit_length() <= len(a) + len(b):
        tails = []
        for ch in b:
            for pos in reversed(positions.get(ch, ())):
                k = bisect_left(tails, pos)
                if k == len(tails):
                    tails.append(pos)
                else:
                    tails[k] = pos
        return len(tails)
    masks = {}
    for ch, indices in positions.items():
        mask = 0
        for pos in indices:
            mask |= 1 << pos
        masks[ch] = mask
    state = 0
    for ch in b:
        mask = masks.get(ch, 0)
        if mask:
            merged = state | mask
            state = merged & ~(merged - ((state << 1) | 1))
    return state.bit_count()