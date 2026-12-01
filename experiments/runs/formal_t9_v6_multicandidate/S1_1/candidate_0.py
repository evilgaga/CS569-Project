from bisect import bisect_left


def longest_common_subsequence(X, Y, m, n):
    if m == 0 or n == 0:
        return 0

    if m <= n:
        indexed, indexed_length = X, m
        scanned, scanned_length = Y, n
    else:
        indexed, indexed_length = Y, n
        scanned, scanned_length = X, m

    postings = {}
    for position in range(indexed_length):
        character = indexed[position]
        if character not in postings:
            postings[character] = []
        postings[character].append(position)

    frontier = []
    for i in range(scanned_length):
        positions = postings.get(scanned[i])
        if positions is None:
            continue
        for position in reversed(positions):
            slot = bisect_left(frontier, position)
            if slot == len(frontier):
                frontier.append(position)
            else:
                frontier[slot] = position

    return len(frontier)
