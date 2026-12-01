def check_expression(exp):
    expected_returns = []
    conventions = {"(": ")", "[": "]", "{": "}"}

    for bracket in exp:
        if bracket in conventions:
            expected_returns.append(conventions[bracket])
        else:
            if not expected_returns or expected_returns[-1] != bracket:
                return False
            expected_returns.pop()

    return not expected_returns
