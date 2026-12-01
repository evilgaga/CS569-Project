def check_expression(exp):
    matching = {")": "(", "]": "[", "}": "{"}
    current = exp

    while current:
        n = len(current)
        if n % 2:
            return False

        plots = n - 1
        best = [0] * (plots + 1)
        take = [False] * plots

        for count in range(1, plots + 1):
            gap = count - 1
            skip_value = best[count - 1]
            best[count] = skip_value

            if matching.get(current[gap + 1]) == current[gap]:
                take_value = 1 + best[max(0, count - 2)]
                if take_value > skip_value:
                    best[count] = take_value
                    take[gap] = True

        if best[plots] == 0:
            return False

        removed = bytearray(n)
        count = plots
        while count > 0:
            gap = count - 1
            if take[gap]:
                removed[gap] = 1
                removed[gap + 1] = 1
                count -= 2
            else:
                count -= 1

        current = "".join(
            char for index, char in enumerate(current)
            if not removed[index]
        )

    return True
