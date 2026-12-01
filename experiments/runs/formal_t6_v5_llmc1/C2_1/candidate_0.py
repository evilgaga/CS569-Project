from math import isqrt


def find_Rotations(str):
    n = len(str)
    if n == 0:
        return 0

    smaller = []
    larger = []
    for divisor in range(1, isqrt(n) + 1):
        if n % divisor == 0:
            smaller.append(divisor)
            partner = n // divisor
            if partner != divisor:
                larger.append(partner)

    candidates = smaller + larger[::-1]

    for distance in candidates:
        stack = list(str)
        for index in range(n - 1, -1, -1):
            lid = str[(index + distance) % n]
            if stack[-1] != lid:
                break
            stack.pop()
        else:
            if not stack:
                return distance
