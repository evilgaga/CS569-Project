from heapq import nsmallest


def count_common(words):
    counts = {}
    for word in words:
        counts[word] = counts.get(word, 0) + 1

    ranked = nsmallest(
        4,
        enumerate(counts.items()),
        key=lambda entry: (-entry[1][1], entry[0]),
    )
    return [item for _, item in ranked]
