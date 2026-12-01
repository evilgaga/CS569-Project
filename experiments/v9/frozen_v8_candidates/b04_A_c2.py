def longest_common_subsequence(X, Y, m, n):
    from bisect import bisect_left

    if m == 0 or n == 0:
        return 0
    a, b = X[:m], Y[:n]
    if len(a) < len(b):
        a, b = b, a
    postings = {}
    for j, character in enumerate(b):
        postings.setdefault(character, []).append(j)
    endpoints = []
    for character in a:
        for position in reversed(postings.get(character, ())):
            k = bisect_left(endpoints, position)
            if k == len(endpoints):
                endpoints.append(position)
            else:
                endpoints[k] = position
    return len(endpoints)