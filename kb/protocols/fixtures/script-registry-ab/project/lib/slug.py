"""Turn a product or customer name into a lowercase file-name-safe slug."""
import re


def slug(name):
    return re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')
