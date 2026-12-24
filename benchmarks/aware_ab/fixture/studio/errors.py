class StudioError(Exception):
    """Base class for expected failures."""


class NotFound(StudioError):
    pass


class ClassFull(StudioError):
    pass


class NotEnoughCredits(StudioError):
    pass
