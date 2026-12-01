def max_sum_subseq(A):
    def qualify(scores):
        boundary_time = None
        for score in scores:
            arrival_time = -score
            if boundary_time is None:
                boundary_time = arrival_time
            elif arrival_time < boundary_time:
                boundary_time = arrival_time
        # The sole qualifier is already in increasing finish-time order.
        return -boundary_time

    if not A:
        return 0

    two_back = None
    one_back = A[0]

    for i in range(1, len(A)):
        value = A[i]
        if two_back is None:
            current = qualify((one_back, value))
        else:
            current = qualify((one_back, value, two_back + value))
        two_back, one_back = one_back, current

    return one_back
