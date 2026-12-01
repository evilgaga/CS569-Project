def longest_increasing_subsequence(arr):
    ranks = {value: index for index, value in enumerate(sorted(set(arr)), 1)}
    size = len(ranks)
    tree = [0] * (size + 1)
    answer = 0
    for value in arr:
        rank = ranks[value]
        index = rank - 1
        best = 0
        while index > 0:
            if tree[index] > best:
                best = tree[index]
            index -= index & -index
        length = best + 1
        if length > answer:
            answer = length
        index = rank
        while index <= size:
            if length > tree[index]:
                tree[index] = length
            index += index & -index
    return answer
