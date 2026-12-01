def longest_increasing_subsequence(arr):
    if not arr:
        return 0
    ending_channels = []
    ribbon_channels = set()
    for i, value in enumerate(arr):
        channels = {2}
        for j in range(i):
            if arr[j] < value:
                channels.update((spacing * 2 for spacing in ending_channels[j]))
        ending_channels.append(channels)
        ribbon_channels.update(channels)
    distance = 1
    while True:
        if all((distance % spacing == 0 for spacing in ribbon_channels)):
            return distance.bit_length() - 1
        distance += 1
