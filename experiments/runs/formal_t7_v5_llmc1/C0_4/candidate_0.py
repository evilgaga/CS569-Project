def max_sum_subseq(A):
    if not A:
        return 0

    previous_two = 0
    previous_one = 0
    largest = A[0]

    for value in A:
        if value > largest:
            largest = value
        current = max(previous_one, previous_two + value)
        previous_two, previous_one = previous_one, current

    return largest if largest < 0 else previous_one
