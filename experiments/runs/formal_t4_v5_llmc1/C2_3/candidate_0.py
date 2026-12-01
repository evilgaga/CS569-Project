def check_expression(exp):
    matching = {"(": ")", "[": "]", "{": "}"}
    remaining = exp

    while remaining:
        n = len(remaining)
        if n % 2:
            return False

        # Plot p corresponds to the pair at positions p and p + 1.
        plots = n - 1
        best = [0] * (plots + 1)
        take = [False] * (plots + 1)

        for count in range(1, plots + 1):
            p = count - 1
            best[count] = best[count - 1]
            if matching.get(remaining[p]) == remaining[p + 1]:
                planted = 1 + best[max(0, count - 2)]
                if planted > best[count]:
                    best[count] = planted
                    take[count] = True

        if best[plots] == 0:
            return False

        removed = bytearray(n)
        count = plots
        while count > 0:
            if take[count]:
                p = count - 1
                removed[p] = removed[p + 1] = 1
                count -= 2
            else:
                count -= 1

        remaining = "".join(
            char for i, char in enumerate(remaining) if not removed[i]
        )

    return True
