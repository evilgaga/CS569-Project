from itertools import combinations

def longest_increasing_subsequence(arr):
    n = len(arr)
    if n == 0:
        return 0
    if all(arr[i] <= arr[i - 1] for i in range(1, n)):
        return 1

    for length in range(n, 1, -1):
        for indices in combinations(range(n), length):
            if all(arr[indices[j - 1]] < arr[indices[j]]
                   for j in range(1, length)):
                return length
    return 1
