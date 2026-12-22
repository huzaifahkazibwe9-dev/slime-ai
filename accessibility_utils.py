"""Strict normalization for simulated accessibility observations."""


def normalize_accessible_ids(observed):
    """Return shooter IDs from a resolver result without guessing its shape.

    None means no observed accessible shooters. Strings and mappings are
    rejected because iterating them would silently produce keys/characters.
    Individual items must be non-empty strings or non-bool integers.
    """
    if observed is None:
        return set()
    if isinstance(observed, (str, bytes, dict)):
        raise TypeError(
            "accessibility_resolver must return an iterable of shooter IDs, "
            "not a string or mapping"
        )
    result = set()
    try:
        for value in observed:
            if type(value) is bool or not isinstance(value, (str, int)):
                raise TypeError(
                    "shooter IDs must be non-empty strings or non-bool integers; "
                    f"got {value!r}"
                )
            if isinstance(value, str) and not value.strip():
                raise ValueError("shooter IDs must be non-empty strings")
            result.add(str(value))
    except TypeError as error:
        if "shooter IDs must be" in str(error):
            raise
        raise TypeError(
            "accessibility_resolver must return an iterable of shooter IDs"
        ) from error
    return result
