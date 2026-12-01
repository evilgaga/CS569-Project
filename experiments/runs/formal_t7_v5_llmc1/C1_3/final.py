def max_sum_subseq(A):
    if not A:
        return 0

    # States: (previous was silence, no pulse), (silence, pulse seen),
    # and (pulse, pulse seen). The fourth combination is unreachable.
    no_pulse = 0
    seen_silence = None
    seen_pulse = None

    for value in A:
        next_silence = seen_silence
        if seen_pulse is not None:
            if next_silence is None or seen_pulse > next_silence:
                next_silence = seen_pulse

        pulse_predecessor = no_pulse
        if seen_silence is not None and seen_silence > pulse_predecessor:
            pulse_predecessor = seen_silence
        next_pulse = pulse_predecessor + value

        seen_silence, seen_pulse = next_silence, next_pulse

    if seen_silence is None:
        return seen_pulse
    return max(seen_silence, seen_pulse)
