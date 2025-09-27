import shortuuid
import uuid

def make_small_uuid() -> str:
    """
    Make a small 6 letter uuid seperated by a -
    Returns: str

    Example:
    make_small_uuid()
    >>> sji-e1w
    """
    u = uuid.uuid4()
    s = shortuuid.encode(u)
    
    short = s[:6]
    short = short.lower()
    short = short[0:3] + '-' + short[3:]

    return short