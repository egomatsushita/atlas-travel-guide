import os

from openai import OpenAI


class AtlasGuide:
    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise EnvironmentError("OPENAI_API_KEY is not set.")

        self.client = OpenAI(api_key=api_key)
        self.conversation: list[dict[str, str]] = []

    def run_chat(self) -> None:
        print("Chat is running")