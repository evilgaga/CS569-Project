from itertools import combinations

def longest_increasing_subsequence(arr):
    for length in range(len(arr), 0, -1):
        for candidate in combinations(arr, length):
            if all(candidate[index - 1] < candidate[index]
                   for index in range(1, length)):
                return length
    return 0
