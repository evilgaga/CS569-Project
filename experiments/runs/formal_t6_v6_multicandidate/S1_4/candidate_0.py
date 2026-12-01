def find_Rotations(str):
    n = len(str)
    if n == 0:
        return 0

    for width in range(1, n):
        if n % width != 0:
            continue

        reference = str[:width]
        for start in range(width, n, width):
            if str[start:start + width] != reference:
                break
        else:
            return width

    return n
