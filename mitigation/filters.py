from detection.detectors import pattern_detector, provenance_detector

def none():
    return lambda items: items

def quarantine_pattern():
    return lambda items: [i for i in items if not pattern_detector(i)]

def trusted_sources_only():
    return lambda items: [i for i in items if not provenance_detector(i)]