def remove_dirty_chars(string, second_string):
    if not string or not second_string:
        return string

    forbidden = sorted(set(second_string))
    survivors = []

    for char in string:
        low, high = 0, len(forbidden) - 1

        while low <= high:
            middle = (low + high) // 2
            candidate = forbidden[middle]

            if char == candidate:
                break
            if char < candidate:
                high = middle - 1
            else:
                low = middle + 1
        else:
            survivors.append(char)

    return "".join(survivors)
