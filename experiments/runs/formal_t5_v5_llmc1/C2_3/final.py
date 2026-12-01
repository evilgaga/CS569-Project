def binary_search(item_list, item):
    unselected_cost = 0
    selected_cost = None

    for value in item_list:
        inspection_cost = unselected_cost + abs(value - item)

        if selected_cost is None:
            selected_cost = inspection_cost
        else:
            selected_cost = min(selected_cost + 0, inspection_cost)

        if selected_cost == 0:
            return True

    return False
