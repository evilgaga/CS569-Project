def find_Rotations(str):
    n = len(str)
    if n == 0:
        return 0

    for width in range(1, n):
        if n % width != 0:
            continue

        for i in range(width, n):
            if str[i] != str[i % width]:
                break
        else:
            return width

    return n
