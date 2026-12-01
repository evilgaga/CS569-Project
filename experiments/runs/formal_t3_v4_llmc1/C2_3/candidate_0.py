def count_common(words):
    counts = {}
    first = {}
    for position, word in enumerate(words):
        if word not in counts:
            counts[word] = 0
            first[word] = position
        counts[word] += 1

    if not counts:
        return []

    entries = [
        (word, count, first[word])
        for word, count in counts.items()
    ]

    def merge_best(left, right):
        result = []
        i = j = 0
        while len(result) < 4 and (i < len(left) or j < len(right)):
            if j == len(right):
                take_left = True
            elif i == len(left):
                take_left = False
            else:
                a, b = left[i], right[j]
                take_left = (-a[1], a[2]) < (-b[1], b[2])
            if take_left:
                result.append(left[i])
                i += 1
            else:
                result.append(right[j])
                j += 1
        return result

    events = [("open", (0, len(entries)))]
    containers = []
    results = []

    while events:
        action, container = events.pop()
        lo, hi = container

        if action == "open":
            containers.append(container)
            events.append(("close", container))
            if hi - lo > 1:
                middle = (lo + hi) // 2
                events.append(("open", (middle, hi)))
                events.append(("open", (lo, middle)))
        else:
            if not containers or containers[-1] is not container:
                raise RuntimeError("Mismatched container closure")
            containers.pop()

            if hi - lo == 1:
                results.append([entries[lo]])
            else:
                right = results.pop()
                left = results.pop()
                results.append(merge_best(left, right))

    if containers or len(results) != 1:
        raise RuntimeError("Unfinished enclosure")

    return [(word, count) for word, count, _ in results[0]]
