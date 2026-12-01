def small_nnum(list1, n):
    k = min(n, len(list1))
    if k == 0:
        return []

    costs = [None] * (k + 1)
    histories = [None] * (k + 1)
    costs[0] = 0

    for processed, value in enumerate(list1, 1):
        for count in range(min(processed, k), 0, -1):
            predecessor_cost = costs[count - 1]
            if predecessor_cost is None:
                continue

            candidate_cost = predecessor_cost + value
            if costs[count] is None or candidate_cost < costs[count]:
                costs[count] = candidate_cost
                histories[count] = (value, histories[count - 1])

    result = []
    history = histories[k]
    while history is not None:
        value, history = history
        result.append(value)

    result.sort()
    return result
