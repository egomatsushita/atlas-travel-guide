class ConfigurationError(Exception):
    ...


class MissingAPIKeyError(ConfigurationError):
    def __init__(self):
        super().__init__("OPENAI_API_KEY environment variable is not set.")