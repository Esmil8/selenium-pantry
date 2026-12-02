from uuid import uuid4


def unique(prefix):
    return f"T4-{prefix}-{uuid4().hex[:10]}"


def long_title(size=80):
    base = "T4-limite-"
    return (base + "x" * size)[:size]
