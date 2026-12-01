def longest_increasing_subsequence(arr):
    values = sorted(set(arr))
    masks = {value: 1 << index for index, value in enumerate(values)}
    state = 0
    for value in arr:
        matches = state | masks[value]
        shifted = (state << 1) | 1
        state = matches & ~(matches - shifted)
    return bin(state).count('1')
