def longest_common_subsequence(X, Y, m, n):
    from bisect import bisect_left
    from collections import Counter

    if not m or not n:
        return 0
    if m < n:
        X, Y, m, n = Y, X, n, m
    a, b = X[:m], Y[:n]
    postings = {}
    for j, c in enumerate(b):
        postings.setdefault(c, []).append(j)
    counts = Counter(a)
    pairs = sum(counts.get(c, 0) * len(positions)
                for c, positions in postings.items())
    if not pairs:
        return 0

    search_work = pairs * n.bit_length()
    bit_work = m * (2 + (n + 63) // 64)
    if search_work <= bit_work:
        endpoints = []
        for c in a:
            for position in reversed(postings.get(c, ())):
                k = bisect_left(endpoints, position)
                if k == len(endpoints):
                    endpoints.append(position)
                else:
                    endpoints[k] = position
        return len(endpoints)

    masks = {}
    for c, positions in postings.items():
        if c in counts:
            mask = 0
            for position in positions:
                mask |= 1 << position
            masks[c] = mask
    state = 0
    for c in a:
        matches = masks.get(c, 0)
        if matches:
            union = state | matches
            state = union & ~(union - ((state << 1) | 1))
    return state.bit_count()