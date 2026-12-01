def count_common(words):
    counts = {}
    first = {}
    for position, word in enumerate(words):
        if word not in counts:
            counts[word] = 0
            first[word] = position
        counts[word] += 1

    tokens = list(counts)
    n = len(tokens)
    if not n:
        return []

    limit = min(4, n)
    # State: (frequency total, negative position total, selected indices).
    base = [(0, 0, ())] + [None] * limit
    two_back = base
    one_back = base

    for plot in range(2 * n - 1):
        is_word = plot % 2 == 0
        index = plot // 2
        if is_word:
            word = tokens[index]
            value = counts[word]
            position_score = -first[word]
        else:
            value = 0
            position_score = 0

        current = one_back.copy()
        for planted in range(1, limit + 1):
            previous = two_back[planted - 1]
            if previous is None:
                continue

            selected = previous[2]
            if is_word:
                selected = selected + (index,)
            candidate = (
                previous[0] + value,
                previous[1] + position_score,
                selected,
            )
            incumbent = current[planted]
            if incumbent is None or candidate[:2] > incumbent[:2]:
                current[planted] = candidate

        two_back, one_back = one_back, current

    selected = one_back[limit][2]
    selected = sorted(
        selected,
        key=lambda i: (-counts[tokens[i]], first[tokens[i]]),
    )
    return [(tokens[i], counts[tokens[i]]) for i in selected]
