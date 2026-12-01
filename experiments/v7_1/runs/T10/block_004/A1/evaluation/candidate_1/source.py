def longest_increasing_subsequence(arr):
    masks = {value: 1 << i for i, value in enumerate(sorted(set(arr)))}
    state = 0
    for value in arr:
        matches = state | masks[value]
        shifted = (state << 1) | 1
        state = matches & ~(matches - shifted)
    return state.bit_count()
