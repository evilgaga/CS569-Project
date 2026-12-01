def longest_increasing_subsequence(arr):
    values = sorted(set(arr))
    positions = {value: index for index, value in enumerate(values)}
    state = 0
    for value in arr:
        matches = 1 << positions[value]
        combined = state | matches
        shifted = (state << 1) | 1
        state = combined & ~(combined - shifted)
    return state.bit_count()
