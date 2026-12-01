def longest_increasing_subsequence(arr):
    n = len(arr)
    best = 0
    stack = [(0, None, 0)]
    while stack:
        index, last, length = stack.pop()
        if length > best:
            best = length
        if length + n - index <= best:
            continue
        value = arr[index]
        stack.append((index + 1, last, length))
        if last is None or value > last:
            stack.append((index + 1, value, length + 1))
    return best
