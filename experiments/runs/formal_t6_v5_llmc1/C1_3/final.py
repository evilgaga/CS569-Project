def find_Rotations(str):
    n = len(str)
    if n == 0:
        return 0

    for displacement in range(1, n + 1):
        probe = displacement % n
        for original in range(n):
            if str[original] != str[probe]:
                break
            probe += 1
            if probe == n:
                probe = 0
        else:
            return displacement
