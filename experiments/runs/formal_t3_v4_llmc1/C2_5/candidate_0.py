from heapq import nsmallest


def count_common(words):
    tallies = {}
    for index, word in enumerate(words):
        if word in tallies:
            tallies[word][0] += 1
        else:
            tallies[word] = [1, index]

    leaders = nsmallest(
        4,
        tallies,
        key=lambda word: (-tallies[word][0], tallies[word][1]),
    )
    return [(word, tallies[word][0]) for word in leaders]
