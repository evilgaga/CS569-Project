def remove_dirty_chars(string, second_string):
    available_lids = {char: char for char in second_string}
    boundary = object()
    missing_lid = object()

    def enclosure_accepts(char):
        opened = [boundary, char]
        offered_lids = (available_lids.get(char, missing_lid), boundary)

        for lid in offered_lids:
            if not opened or opened[-1] != lid:
                return False
            opened.pop()

        return not opened

    return "".join(char for char in string if not enclosure_accepts(char))
