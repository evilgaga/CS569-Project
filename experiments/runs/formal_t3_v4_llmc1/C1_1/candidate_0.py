from heapq import nsmallest


def count_common(words):
    accounting = {}
    for ordinal, word in enumerate(words):
        if word in accounting:
            accounting[word][0] += 1
        else:
            accounting[word] = [1, ordinal]

    selected = nsmallest(
        4,
        accounting.items(),
        key=lambda item: (-item[1][0], item[1][1]),
    )
    return [(word, stats[0]) for word, stats in selected]
