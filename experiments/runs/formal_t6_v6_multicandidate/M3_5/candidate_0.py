def find_Rotations(str):
    n = len(str)
    if n == 0:
        return 0

    prefix = [0] * n
    for i in range(1, n):
        matched = prefix[i - 1]
        while matched > 0 and str[i] != str[matched]:
            matched = prefix[matched - 1]
        if str[i] == str[matched]:
            matched += 1
        prefix[i] = matched

    period = n - prefix[-1]
    return period if n % period == 0 else n
