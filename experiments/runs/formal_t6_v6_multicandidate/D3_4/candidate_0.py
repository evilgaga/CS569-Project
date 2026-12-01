def find_Rotations(str):
    if not str:
        return 0
    return (str + str).find(str, 1)
