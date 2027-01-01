"""Constructed pure Python snippets. The entire valid input domain is 1..9 items."""
ITEMS = range(1, 10)

BEFORE = """
def quote(n):
    return {'fee': 3, 'points': 1 + n // 4}
"""

# One edit changes fee and points together.
CHANGE = """
def band(n):
    return min(n // 3, 2)

def quote(n):
    return {'fee': 3 - band(n), 'points': 2 * band(n)}
"""

# Later, a tuple replaces the named outputs. fee() is for a different product.
REWRITE = """
def level(n):
    return (n >= 3) + (n >= 6)

def summary(n):
    return 2 * level(n), 3 - level(n)

def fee(n):
    return 3 - n // 3
"""

# The destination independently extracted its own level().
TARGET = """
def level(n):
    return n // 4

def quote(n):
    return {'fee': 3, 'points': 1 + level(n)}
"""
