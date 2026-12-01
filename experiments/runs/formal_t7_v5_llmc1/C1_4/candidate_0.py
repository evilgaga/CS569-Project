def max_sum_subseq(A):
    if not A:
        return 0

    states = {(False, False): 0}

    for value in A:
        next_states = {}
        for (previous_selected, any_selected), score in states.items():
            skip_state = (False, any_selected)
            if skip_state not in next_states or score > next_states[skip_state]:
                next_states[skip_state] = score

            if not previous_selected:
                select_state = (True, True)
                selected_score = score + value
                if (
                    select_state not in next_states
                    or selected_score > next_states[select_state]
                ):
                    next_states[select_state] = selected_score

        states = next_states

    return max(
        score
        for (_, any_selected), score in states.items()
        if any_selected
    )
