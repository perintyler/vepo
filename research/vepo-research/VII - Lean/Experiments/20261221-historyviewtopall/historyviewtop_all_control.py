"""Cross-check all unrestricted reduced validations at width two."""
from historyviewtop_identified_control import compare,profiles


def run(where,build=False):
    compare(where,False,profiles(2))
