def max_sum_subseq(A):
    if not A:
        return 0

    largest = max(A)
    if largest <= 0:
        return largest

    low = largest
    high = sum(value for value in A if value > 0)

    def feasible(target):
        # Best sums for prefixes ending two and one positions earlier.
        two_back = 0
        one_back = 0
        for value in A:
            current = max(one_back, two_back + value)
            if current >= target:
                return True
            two_back, one_back = one_back, current
        return False

    while low < high:
        middle = (low + high + 1) // 2
        if feasible(middle):
            low = middle
        else:
            high = middle - 1

    return low
