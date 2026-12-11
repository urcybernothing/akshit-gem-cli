class AgxError(Exception):
    """Base class for expected user-facing errors."""


class ConfigError(AgxError):
    pass


class ProjectError(AgxError):
    pass


class AgentError(AgxError):
    pass
