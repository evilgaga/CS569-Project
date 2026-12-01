def longest_increasing_subsequence(arr):
    if not arr:
        return 0

    ending_channels = []
    ribbon_channels = set()

    for i, value in enumerate(arr):
        channels = {2}  # A one-element subsequence has spacing 2**1.
        for j in range(i):
            if arr[j] < value:
                channels.update(
                    spacing * 2 for spacing in ending_channels[j]
                )
        ending_channels.append(channels)
        ribbon_channels.update(channels)

    # On the conceptual circular ribbon, channel spacing p places
    # marks precisely at positions divisible by p. A uniform turn d
    # restores that entire channel if and only if d % p == 0.
    distance = 1
    while True:
        if all(distance % spacing == 0 for spacing in ribbon_channels):
            return distance.bit_length() - 1
        distance += 1
