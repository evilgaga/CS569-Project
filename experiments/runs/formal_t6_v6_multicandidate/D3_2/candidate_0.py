def find_Rotations(str):
    n = len(str)
    if n == 0:
        return 0

    position = (str + str).find(str, 1, 2 * n - 1)
    return position if position != -1 else n
