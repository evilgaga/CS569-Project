def find_Rotations(str):
    n = len(str)
    if n == 0:
        return 0
    return (str + str).find(str, 1)
