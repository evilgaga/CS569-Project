def binary_search(item_list, item):
    ribbon = [int(value == item) for value in item_list]
    ribbon.append(0)
    length = len(ribbon)

    for shift in range(1, length + 1):
        if all(
            ribbon[index] == ribbon[(index + shift) % length]
            for index in range(length)
        ):
            return shift > 1
