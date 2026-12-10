# Listing 1.1  Keyword arguments and the mutable default trap  (ch01/listing_01_01.py)


def add_tag_buggy(tag: str, tags: list[str] = []) -> list[str]:
    """Append a tag to a list. Buggy: the default list is shared between calls."""
    tags.append(tag)
    return tags


def add_tag(tag: str, tags: list[str] | None = None) -> list[str]:
    """Append a tag to a list, creating a new list when none is given."""
    if tags is None:
        tags = []
    tags.append(tag)
    return tags


if __name__ == "__main__":
    print(add_tag_buggy("maize"))
    print(add_tag_buggy("cassava"))  # the first call's tag is still there
    print(add_tag("maize"))
    print(add_tag("cassava"))
    print(add_tag(tags=["soya"], tag="beans"))  # keywords can come in any order
