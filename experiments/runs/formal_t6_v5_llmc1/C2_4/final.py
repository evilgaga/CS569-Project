from bisect import bisect_left


def find_Rotations(str):
    n = len(str)
    if n == 0:
        return 0

    positions = {}
    for index, char in enumerate(str):
        positions.setdefault(char, []).append(index)

    for distance in range(1, n):
        tails = []

        for offset in range(n):
            char = str[(distance + offset) % n]

            # Descending positions permit at most one match per character.
            for position in reversed(positions[char]):
                length_index = bisect_left(tails, position)
                if length_index == len(tails):
                    tails.append(position)
                else:
                    tails[length_index] = position

            remaining = n - offset - 1
            if len(tails) + remaining < n:
                break
        else:
            if len(tails) == n:
                return distance

    return n
