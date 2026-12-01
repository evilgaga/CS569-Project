from bisect import bisect_left


def remove_dirty_chars(string, second_string):
    if not string or not second_string:
        return string

    directory = sorted(set(second_string))
    size = len(directory)
    survivors = []

    for char in string:
        position = bisect_left(directory, char)
        if position == size or directory[position] != char:
            survivors.append(char)

    return "".join(survivors)
