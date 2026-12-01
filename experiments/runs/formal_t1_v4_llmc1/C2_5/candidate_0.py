def small_nnum(list1, n):
    if n == 0:
        return []

    arrivals = sorted(list1)
    prohibited_badges = range(n, len(arrivals))

    return [
        value
        for badge, value in enumerate(arrivals)
        if badge not in prohibited_badges
    ]
