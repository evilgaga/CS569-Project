def longest_common_subsequence(X, Y, m, n):
    memo = {}

    def make_frame(i, j):
        if i == 0 or j == 0:
            dependencies = ()
        elif X[i - 1] == Y[j - 1]:
            dependencies = ((i - 1, j - 1),)
        else:
            dependencies = ((i - 1, j), (i, j - 1))
        return [(i, j), dependencies, []]

    stack = [make_frame(m, n)]

    def accept_lid(lid):
        if not stack:
            raise RuntimeError("No open container for result")
        _, dependencies, values = stack[-1]
        if len(values) >= len(dependencies):
            raise RuntimeError("Container is not awaiting a dependency")
        key, value = lid
        if dependencies[len(values)] != key:
            raise RuntimeError("Dependency lid mismatch")
        values.append(value)

    while stack:
        key, dependencies, values = stack[-1]

        if len(values) < len(dependencies):
            dependency = dependencies[len(values)]
            if dependency in memo:
                accept_lid((dependency, memo[dependency]))
            else:
                stack.append(make_frame(*dependency))
            continue

        i, j = key
        if i == 0 or j == 0:
            result = 0
        elif len(dependencies) == 1:
            result = values[0] + 1
        else:
            result = max(values)

        memo[key] = result
        stack.pop()

        if stack:
            accept_lid((key, result))
        else:
            if key != (m, n):
                raise RuntimeError("Unfinished root enclosure")
            return result
