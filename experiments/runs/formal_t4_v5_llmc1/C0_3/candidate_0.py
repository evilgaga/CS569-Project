def check_expression(exp):
    stack = []
    matching = {')': '(', ']': '[', '}': '{'}

    for char in exp:
        if char in matching:
            if not stack or stack.pop() != matching[char]:
                return False
        else:
            stack.append(char)

    return not stack
