def binary_search(item_list, item):
    for key in item_list:
        if key < item:
            continue
        return key == item
    return False
