def remove_dirty_chars(string, second_string):
    if not string or not second_string:
        return string

    prohibited = set(second_string)
    return "".join(char for char in string if char not in prohibited)
