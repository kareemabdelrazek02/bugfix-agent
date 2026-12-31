"""Splits text into words for the search."""

import re


def get_words(text):
    return set(re.findall(r"\w+", text.lower()))
