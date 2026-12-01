def max_sum_subseq(A):
    if not A:
        return 0

    silent_unused = 0
    silent_used = None
    pulse_used = None

    for value in A:
        # Silence can follow either previous output.
        next_silent_used = silent_used
        if pulse_used is not None:
            if next_silent_used is None or pulse_used > next_silent_used:
                next_silent_used = pulse_used

        # A pulse can follow only silence.
        best_silent = silent_unused
        if silent_used is not None and silent_used > best_silent:
            best_silent = silent_used
        next_pulse_used = best_silent + value

        silent_used, pulse_used = next_silent_used, next_pulse_used

    if silent_used is None:
        return pulse_used
    return max(silent_used, pulse_used)
