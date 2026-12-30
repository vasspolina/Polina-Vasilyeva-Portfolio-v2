"""Last lines on the Verizon page: no paragraph, caption or list item ends on a line of one word."""
import functools, re
_END = re.compile(r"([^<>\s]+[\s ]+[^<>\s]+) ([^<>\s]+)(</(?:p|figcaption|li|h[2-6]|dd|dt)>|(?:</span>)+</(?:h[2-6]|figcaption)>|</b></p>)")
def keep(html):
    """The last two words are held together, and a hyphen in the last word does not break ("sign-off")."""
    return _END.sub(lambda m: f"{m[1]}\u00a0{m[2].replace('-', '-' + chr(0x2060))}{m[3]}", html)
def kept(f):
    @functools.wraps(f)
    def g(*a, **k): return keep(f(*a, **k))
    return g
