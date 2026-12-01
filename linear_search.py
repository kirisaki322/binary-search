"""Linear search that returns the first matching index."""


def linear_search(items, target):
    """Return the first zero-based index of target, or -1 if it is absent."""
    for index, item in enumerate(items):
        if item == target:
            return index
    return -1
