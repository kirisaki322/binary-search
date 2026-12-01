"""Iterative binary search in a list sorted in ascending order."""


def binary_search(items, target):
    """Return the zero-based index of a match, or -1 if target is absent."""
    left, right = 0, len(items) - 1
    while left <= right:
        middle = (left + right) // 2
        item = items[middle]
        if item == target:
            return middle
        if item < target:
            left = middle + 1
        else:
            right = middle - 1
    return -1
