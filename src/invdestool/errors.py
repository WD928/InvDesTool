class InvDesToolError(Exception):
    """Base exception for errors users can act on."""


class ConfigurationError(InvDesToolError, ValueError):
    pass


class DownloadError(InvDesToolError):
    pass


class InferenceError(InvDesToolError):
    def __init__(self, message, output_dir=None):
        super().__init__(message)
        self.output_dir = output_dir
