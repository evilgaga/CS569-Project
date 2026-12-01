def binary_search(item_list, item):
    prohibited_badges = {item}
    exit_line = (
        badge for badge in item_list
        if badge not in prohibited_badges
    )
    admitted_count = sum(1 for _ in exit_line)
    return admitted_count < len(item_list)
