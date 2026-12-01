def longest_increasing_subsequence(arr):
    n = len(arr)
    if n == 0:
        return 0
    if all(arr[i] <= arr[i - 1] for i in range(1, n)):
        return 1
    edges = [
        [j for j in range(i + 1, n) if arr[i] >= arr[j]]
        for i in range(n)
    ]
    left_match = [-1] * n
    right_match = [-1] * n
    matching = 0
    for root in range(n):
        queue = [root]
        seen_left = [False] * n
        seen_left[root] = True
        parent = [-1] * n
        head = 0
        endpoint = -1
        while head < len(queue) and endpoint == -1:
            left = queue[head]
            head += 1
            for right in edges[left]:
                if parent[right] != -1:
                    continue
                parent[right] = left
                mate = right_match[right]
                if mate == -1:
                    endpoint = right
                    break
                if not seen_left[mate]:
                    seen_left[mate] = True
                    queue.append(mate)
        if endpoint != -1:
            right = endpoint
            while right != -1:
                left = parent[right]
                previous_right = left_match[left]
                left_match[left] = right
                right_match[right] = left
                right = previous_right
            matching += 1
    return n - matching
