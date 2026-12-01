def longest_increasing_subsequence(arr):
    if not arr:
        return 0
    if all(arr[i] <= arr[i - 1] for i in range(1, len(arr))):
        return 1

    positions = {value: index for index, value in enumerate(sorted(set(arr)))}
    state = 0
    for value in arr:
        matches = 1 << positions[value]
        union = state | matches
        shifted = (state << 1) | 1
        state = union & ~(union - shifted)
    return state.bit_count()
