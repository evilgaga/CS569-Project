def check_expression(exp):
    stack = []
    matching = {')': '(', ']': '[', '}': '{'}

    for bracket in exp:
        if bracket in matching:
            if not stack or stack.pop() != matching[bracket]:
                return False
        else:
            stack.append(bracket)

    return not stack
