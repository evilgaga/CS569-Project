def longest_increasing_subsequence(arr):
    values = sorted(set(arr))
    ranks = {value: index + 1 for index, value in enumerate(values)}
    size = len(values)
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
        current = best + 1
        index = rank
        while index <= size:
            if current > tree[index]:
                tree[index] = current
            index += index & -index
        if current > answer:
            answer = current
    return answer
