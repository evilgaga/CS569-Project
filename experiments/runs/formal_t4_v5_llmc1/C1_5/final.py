def check_expression(exp):
    required_returns = []
    conventions = {"(": ")", "[": "]", "{": "}"}

    for bracket in exp:
        if bracket in conventions:
            required_returns.append(conventions[bracket])
        else:
            if not required_returns or required_returns[-1] != bracket:
                return False
            required_returns.pop()

    return not required_returns
