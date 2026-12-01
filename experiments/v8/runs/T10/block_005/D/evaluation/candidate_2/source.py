from bisect import bisect_left

def longest_increasing_subsequence(arr):
    tails = []
    for value in arr:
        if not tails:
            tails.append(value)
        elif value <= tails[0]:
            tails[0] = value
        else:
            index = bisect_left(tails, value)
            if index == len(tails):
                tails.append(value)
            else:
                tails[index] = value
    return len(tails)
