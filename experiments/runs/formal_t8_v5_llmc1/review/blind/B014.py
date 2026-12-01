def min_cost(cost, m, n):
    stack = [(0, 0, -1, cost[0][0], 0, 0)]
    answer = None
    while stack:
        r, c, incoming, total, best, before = stack.pop()
        if r == m and c == n:
            candidate = total - best
            if answer is None or candidate < answer:
                answer = candidate
            continue
        for direction, dr, dc in ((0, 0, 1), (1, 1, 0)):
            nr, nc = (r + dr, c + dc)
            if nr > m or nc > n:
                continue
            next_best = best
            next_before = before
            if incoming != -1:
                if incoming != direction:
                    next_best = max(best, before + cost[r][c])
                next_before = best
            stack.append((nr, nc, direction, total + cost[nr][nc], next_best, next_before))
    return answer
