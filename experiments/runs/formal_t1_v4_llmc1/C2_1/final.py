def small_nnum(list1, n):
    k = min(n, len(list1))
    if k == 0:
        return []

    costs = [None] * (k + 1)
    costs[0] = 0
    choices = []

    for i, value in enumerate(list1):
        selected = bytearray(k + 1)
        for j in range(min(i + 1, k), 0, -1):
            predecessor = costs[j - 1]
            if predecessor is not None:
                candidate = predecessor + value
                if costs[j] is None or candidate < costs[j]:
                    costs[j] = candidate
                    selected[j] = 1
        choices.append(selected)

    result = []
    remaining = k
    for i in range(len(list1) - 1, -1, -1):
        if choices[i][remaining]:
            result.append(list1[i])
            remaining -= 1
            if remaining == 0:
                break

    result.sort()
    return result
