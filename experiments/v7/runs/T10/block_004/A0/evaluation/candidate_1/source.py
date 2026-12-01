def longest_increasing_subsequence(arr):
    n = len(arr)
    if n < 2:
        return n
    if all(arr[i - 1] < arr[i] for i in range(1, n)):
        return n

    reference = sorted(set(arr))
    masks = {value: 1 << i for i, value in enumerate(reference)}
    state = 0
    for value in arr:
        matches = state | masks[value]
        shifted = (state << 1) | 1
        state = matches & ~(matches - shifted)
    return state.bit_count()
