def remove_dirty_chars(string, second_string):
    if not string or not second_string:
        return string

    survival = {}
    result = []

    for char in string:
        if char not in survival:
            ribbon = b"\x00" + bytes(
                other == char for other in second_string
            )
            length = len(ribbon)

            for distance in range(1, length + 1):
                if ribbon[distance:] + ribbon[:distance] == ribbon:
                    survival[char] = distance == 1
                    break

        if survival[char]:
            result.append(char)

    return "".join(result)
