def find_Rotations(str):
    n = len(str)
    if n == 0:
        return 0

    doubled = str + str
    prohibited = {
        distance
        for distance in range(1, n + 1)
        if not doubled.startswith(str, distance)
    }

    exit_line = (
        distance
        for distance in range(1, n + 1)
        if distance not in prohibited
    )
    return next(exit_line)
