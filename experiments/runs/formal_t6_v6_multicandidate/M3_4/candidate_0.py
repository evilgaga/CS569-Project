def find_Rotations(str):
    n = len(str)
    if n == 0:
        return 0

    prefix = [0] * n
    matched = 0

    for i in range(1, n):
        char = str[i]
        while matched > 0 and char != str[matched]:
            matched = prefix[matched - 1]
        if char == str[matched]:
            matched += 1
        prefix[i] = matched

    period = n - prefix[-1]
    return period if n % period == 0 else n
