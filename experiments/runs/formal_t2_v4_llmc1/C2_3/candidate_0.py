def remove_dirty_chars(string, second_string):
    if not string or not second_string:
        return string

    lids = {}
    for char in second_string:
        value = ord(char)
        node = lids
        for byte in (value >> 16, (value >> 8) & 255, value & 255):
            child = node.get(byte)
            if child is None:
                child = {}
                node[byte] = child
            node = child

    result = []
    for char in string:
        value = ord(char)
        containers = [value & 255, (value >> 8) & 255, value >> 16]
        node = lids

        while containers:
            matching_lid = node.get(containers[-1])
            if matching_lid is None:
                break
            containers.pop()
            node = matching_lid

        if containers:
            result.append(char)

    return "".join(result)
