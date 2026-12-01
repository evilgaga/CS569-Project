from heapq import nsmallest


def count_common(words):
    n = len(words)
    if n == 0:
        return []

    doubled = words + words
    size = len(doubled)
    z = [0] * size
    left = right = 0

    for i in range(1, size):
        if i <= right:
            z[i] = min(right - i + 1, z[i - left])

        while (
            i + z[i] < size
            and doubled[z[i]] == doubled[i + z[i]]
        ):
            z[i] += 1

        if i + z[i] - 1 > right:
            left = i
            right = i + z[i] - 1

    for distance in range(1, n + 1):
        if z[distance] >= n:
            period = distance
            break

    repetitions = n // period
    counts = {}
    for index in range(period):
        word = words[index]
        if word in counts:
            counts[word][0] += repetitions
        else:
            counts[word] = [repetitions, index]

    selected = nsmallest(
        4,
        counts,
        key=lambda word: (-counts[word][0], counts[word][1]),
    )
    return [(word, counts[word][0]) for word in selected]
