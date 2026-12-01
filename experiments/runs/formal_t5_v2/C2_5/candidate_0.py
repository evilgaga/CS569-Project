def binary_search(item_list, item):
    left, right = 0, len(item_list) - 1

    while left <= right:
        mid = (left + right) // 2
        value = item_list[mid]

        if value == item:
            return True
        if value < item:
            left = mid + 1
        else:
            right = mid - 1

    return False
