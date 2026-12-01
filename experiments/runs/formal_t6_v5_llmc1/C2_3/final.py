def find_Rotations(str):
    n = len(str)
    if n == 0:
        return 0

    for distance in range(1, n + 1):
        if str[distance:] + str[:distance] == str:
            return distance
