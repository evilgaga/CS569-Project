def longest_increasing_subsequence(arr):
    n = len(arr)
    if all(arr[i - 1] < arr[i] for i in range(1, n)):
        return n

    best = 0
    stack = [(0, None, 0)]
    while stack:
        index, previous, length = stack.pop()
        if length > best:
            best = length
        if length + n - index <= best:
            continue

        value = arr[index]
        stack.append((index + 1, previous, length))
        if previous is None or previous < value:
            stack.append((index + 1, value, length + 1))

    return best
