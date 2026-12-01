def binary_search(item_list, item):
    left, right = 0, len(item_list) - 1

    while left <= right:
        middle = (left + right) // 2
        value = item_list[middle]

        if value == item:
            return True
        if value < item:
            left = middle + 1
        else:
            right = middle - 1

    return False
