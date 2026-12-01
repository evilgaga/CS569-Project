def binary_search(item_list, item):
    longest = 0
    longest_without_item = 0
    last = None
    last_without_item = None

    for value in item_list:
        if last is None or value > last:
            longest += 1
            last = value

        if value != item:
            if last_without_item is None or value > last_without_item:
                longest_without_item += 1
                last_without_item = value

    return longest > longest_without_item
