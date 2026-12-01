def check_expression(exp):
    n = len(exp)
    if n == 0:
        return True

    for distance in range(1, n + 1):
        if exp[distance:] + exp[:distance] == exp:
            period = distance
            break

    matching = {")": "(", "]": "[", "}": "{"}
    stack = []

    for index in range(period):
        bracket = exp[index]
        if bracket in "([{":
            stack.append(bracket)
        elif not stack or stack.pop() != matching[bracket]:
            return False

    return not stack
