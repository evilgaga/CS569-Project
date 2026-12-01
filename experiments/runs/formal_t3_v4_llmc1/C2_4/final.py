def count_common(words):
    n = len(words)
    if n == 0:
        return []

    distinct = dict.fromkeys(words)
    frequencies = []

    for target in distinct:
        # The second sequence is implicitly [target] * n.
        previous = [0] * (n + 1)

        for token in words:
            current = [0] * (n + 1)
            for j in range(1, n + 1):
                if token == target:
                    current[j] = previous[j - 1] + 1
                else:
                    current[j] = max(previous[j], current[j - 1])
            previous = current

        frequencies.append((target, previous[n]))

    frequencies.sort(key=lambda pair: -pair[1])
    return frequencies[:4]
