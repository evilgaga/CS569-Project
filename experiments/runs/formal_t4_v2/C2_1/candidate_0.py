def check_expression(exp):
    matching = {')': '(', ']': '[', '}': '{'}
    stack = []

    for bracket in exp:
        if bracket in '([{':
            stack.append(bracket)
        elif not stack or stack.pop() != matching[bracket]:
            return False

    return not stack
