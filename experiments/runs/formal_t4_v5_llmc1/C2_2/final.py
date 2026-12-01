from bisect import bisect_left


def check_expression(exp):
    closing_for = {"(": ")", "[": "]", "{": "}"}
    stack = []
    expected = []

    for char in exp:
        if char in closing_for:
            stack.append(char)
            expected.append(char)
        else:
            if not stack:
                return False
            expected.append(closing_for[stack.pop()])

    if stack:
        return False

    positions = {char: [] for char in "()[]{}"}
    for index, char in enumerate(expected):
        positions[char].append(index)

    # tails[k] is the smallest final position of an increasing
    # selection of length k + 1 seen so far.
    tails = []
    for char in exp:
        for position in reversed(positions[char]):
            length_index = bisect_left(tails, position)
            if length_index == len(tails):
                tails.append(position)
            else:
                tails[length_index] = position

    return len(tails) == len(exp)
