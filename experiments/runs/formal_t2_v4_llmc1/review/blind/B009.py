def remove_dirty_chars(string, second_string):
    denied = set(second_string)
    return ''.join((char for char in string if char not in denied))
