def remove_dirty_chars(string, second_string):
    if not string or not second_string:
        return string

    excluded = set(second_string)
    return ''.join(char for char in string if char not in excluded)
