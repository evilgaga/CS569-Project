def remove_dirty_chars(string, second_string):
    if not string or not second_string:
        return string

    directory = sorted(set(second_string))
    survivors = []

    for char in string:
        low, high = 0, len(directory) - 1

        while low <= high:
            middle = (low + high) // 2
            entry = directory[middle]

            if char == entry:
                break
            if char < entry:
                high = middle - 1
            else:
                low = middle + 1
        else:
            survivors.append(char)

    return "".join(survivors)
