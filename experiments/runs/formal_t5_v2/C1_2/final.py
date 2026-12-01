def binary_search(item_list, item):
    low, high = 0, len(item_list) - 1

    while low <= high:
        mid = (low + high) // 2
        value = item_list[mid]

        if value == item:
            return True
        if value < item:
            low = mid + 1
        else:
            high = mid - 1

    return False
