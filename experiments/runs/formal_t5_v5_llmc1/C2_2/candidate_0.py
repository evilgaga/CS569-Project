def binary_search(item_list, item):
    events = [("enter", (0, len(item_list)))]
    opened = []
    result = False

    while events:
        action, payload = events.pop()

        if action == "enter":
            low, high = payload
            matched = False
            child = None

            if low < high:
                middle = (low + high) // 2
                value = item_list[middle]
                if value == item:
                    matched = True
                elif item < value:
                    child = (low, middle)
                else:
                    child = (middle + 1, high)

            # Each invocation has its own identity and matching return lid.
            frame = (object(), matched, child is not None)
            opened.append(frame)
            events.append(("return", frame))

            if child is not None:
                events.append(("enter", child))

        else:
            if not opened or opened[-1] is not payload:
                return False

            frame = opened.pop()
            _, matched, has_child = frame
            result = matched or (has_child and result)

    if opened:
        return False
    return result
