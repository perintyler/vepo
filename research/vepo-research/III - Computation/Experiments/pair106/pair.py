def choose(states,current,following):
    """Two exclusive readers. None means empty or end of input."""
    a,b=states
    if a==current:return 1 if b!=current else None
    if b==current:return 0
    return int(following is not None and b==following)

