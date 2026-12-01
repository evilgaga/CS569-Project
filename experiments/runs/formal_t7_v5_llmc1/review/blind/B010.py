def max_sum_subseq(A):
    if not A:
        return 0
    no_pulse = 0
    silence_seen = None
    pulse = None
    for value in A:
        predecessor = no_pulse
        if silence_seen is not None:
            predecessor = max(predecessor, silence_seen)
        next_pulse = predecessor + value
        next_silence_seen = silence_seen
        if pulse is not None:
            if next_silence_seen is None:
                next_silence_seen = pulse
            else:
                next_silence_seen = max(next_silence_seen, pulse)
        pulse = next_pulse
        silence_seen = next_silence_seen
    if silence_seen is None:
        return pulse
    return max(silence_seen, pulse)
