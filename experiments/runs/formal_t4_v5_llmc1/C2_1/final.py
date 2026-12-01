def check_expression(exp):
    closing_for = {"(": ")", "[": "]", "{": "}"}
    stack = []
    i = 0
    n = len(exp)

    while i < n:
        char = exp[i]
        if char in closing_for:
            stack.append(char)
            i += 1
            continue

        start = i
        while i < n and exp[i] not in closing_for:
            i += 1

        length = i - start
        if length > len(stack):
            return False

        required = [
            closing_for[stack[-1 - offset]]
            for offset in range(length)
        ]

        previous = [0] * (length + 1)
        for position in range(start, i):
            actual = exp[position]
            current = [0] * (length + 1)
            for j, expected in enumerate(required, 1):
                if actual == expected:
                    current[j] = previous[j - 1] + 1
                else:
                    current[j] = max(previous[j], current[j - 1])
            previous = current

        if previous[length] != length:
            return False

        del stack[-length:]

    return not stack
