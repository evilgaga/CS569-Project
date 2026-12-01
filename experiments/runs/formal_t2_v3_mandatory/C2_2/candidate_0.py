def remove_dirty_chars(string, second_string):
    survives = {}
    result = []

    for character in string:
        if character not in survives:
            ribbon = b"\x00" + bytes(
                other == character for other in second_string
            )
            first_restoring_rotation = (ribbon + ribbon).find(ribbon, 1)
            survives[character] = first_restoring_rotation == 1

        if survives[character]:
            result.append(character)

    return "".join(result)
