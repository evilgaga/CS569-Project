def max_sum_subseq(A):
    if not A:
        return 0

    two_back = 0
    one_back = 0
    largest = A[0]

    for value in A:
        largest = max(largest, value)
        two_back, one_back = one_back, max(one_back, two_back + value)

    return max(one_back, largest) if largest >= 0 else largest
