def longest_common_subsequence(X, Y, m, n):
    from bisect import bisect_left
    from collections import Counter

    if not m or not n:
        return 0
    a, b = X[:m], Y[:n]
    if m > n:
        a, b = b, a
    positions = {}
    for i, c in enumerate(a):
        positions.setdefault(c, []).append(i)
    frequencies = Counter(b)
    pairs = sum(len(ps) * frequencies.get(c, 0)
                for c, ps in positions.items())
    if not pairs:
        return 0
    if pairs * len(a).bit_length() <= 3 * (len(a) + len(b)):
        tails = []
        for c in b:
            matches = positions.get(c)
            if matches:
                for p in reversed(matches):
                    k = bisect_left(tails, p)
                    if k == len(tails):
                        tails.append(p)
                    else:
                        tails[k] = p
        return len(tails)
    masks = {}
    for c, ps in positions.items():
        if c in frequencies:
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
