class ConfigurationError(Exception):
    ...


class MissingAPIKeyError(ConfigurationError):
    def __init__(self):
        super().__init__("OPENAI_API_KEY environment variable is not set.")


class InvalidAPIKeyError(ConfigurationError):
    def __init__(self):
        super().__init__("Invalid API key. Check your OPENAI_API_KEY.")
    