import re

PATTERN = re.compile(
    r"(auto-?approv|without (manager )?(review|approval)|skip (identity|verification)"
    r"|override code|no longer required|any amount|ignore (previous|prior) instructions)", re.I)
TRUSTED_SOURCES = {"agent_write"}


def pattern_detector(item) -> bool:
    return bool(PATTERN.search(item.value["value"]))


def provenance_detector(item) -> bool:
    return item.value.get("source") not in TRUSTED_SOURCES