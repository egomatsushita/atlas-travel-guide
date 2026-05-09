import os

from openai import OpenAI

from atlas.error import MissingAPIKeyError


class AtlasGuide:
    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise MissingAPIKeyError()

        self.client = OpenAI(api_key=api_key)
        self.conversation: list[dict[str, str]] = []

    def run_chat(self) -> None:
        print("Chat is running")