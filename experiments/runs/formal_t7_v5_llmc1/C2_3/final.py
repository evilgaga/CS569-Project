def max_sum_subseq(A):
    n = len(A)
    if n == 0:
        return 0

    period = n
    for shift in range(1, n + 1):
        if all(A[i] == A[(i + shift) % n] for i in range(n)):
            period = shift
            break

    # None represents an impossible transition (negative infinity).
    def multiply(left, right):
        result = []
        for row in range(2):
            for col in range(2):
                best = None
                for k in range(2):
                    a = left[2 * row + k]
                    b = right[2 * k + col]
                    if a is not None and b is not None:
                        value = a + b
                        if best is None or value > best:
                            best = value
                result.append(best)
        return tuple(result)

    identity = (0, None, None, 0)
    block = identity
    for i in range(period):
        # (best_prefix, best_previous_prefix) -> next state.
        transition = (0, A[i], 0, None)
        block = multiply(transition, block)

    repetitions = n // period
    combined = identity
    while repetitions:
        if repetitions & 1:
            combined = multiply(block, combined)
        repetitions >>= 1
        if repetitions:
            block = multiply(block, block)

    # Both initial prefix states have value zero.
    best = max(value for value in combined[:2] if value is not None)
    return best if best > 0 else max(A)
