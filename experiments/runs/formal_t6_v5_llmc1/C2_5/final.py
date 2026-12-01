def find_Rotations(str):
    n = len(str)
    if n == 0:
        return 0

    for distance in range(1, n):
        if n % distance:
            continue

        best_two_back = 0
        best_one_back = 0

        for i in range(n):
            mismatch = int(str[i] != str[(i + distance) % n])
            best_current = max(
                best_one_back,
                best_two_back + mismatch,
            )
            best_two_back, best_one_back = best_one_back, best_current

        if best_one_back == 0:
            return distance

    return n
