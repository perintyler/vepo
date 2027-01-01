def charge(ms):
    minutes, remainder = divmod(ms, 60_000)
    return 3 * (minutes + bool(remainder))


def display(ms):
    return ms // 1_000


GIT_RULE = "/plans/**"
