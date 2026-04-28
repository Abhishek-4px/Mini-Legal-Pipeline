import logging

def setup_logger(name="pipeline"):
    log = logging.getLogger(name)
    log.setLevel(logging.INFO)
    ch = logging.StreamHandler()
    ch.setFormatter(logging.Formatter('%(levelname)s: %(message)s'))
    if not log.handlers: log.addHandler(ch)
    return log