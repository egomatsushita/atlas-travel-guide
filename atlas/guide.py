import logging
import os

from openai import (
    OpenAI,
    AuthenticationError,
    RateLimitError,
    APIConnectionError,
    BadRequestError,
    APIStatusError,
)

from atlas.error import InvalidAPIKeyError, MissingAPIKeyError
from atlas.prompts import ASSISTANT_INITIAL_PROMPT, SYSTEM_PROMPT

logger = logging.getLogger(__name__)


class AtlasGuide:
    _SEPARATOR = "-" * 90
    _TEMPERATURE = 0
    _MAX_COMPLETION_TOKENS = 1000

    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise MissingAPIKeyError()

        self.client: OpenAI = OpenAI(api_key=api_key)
        self.conversation: list[dict[str, str]] = self._build_initial_conversation()

    def _build_initial_conversation(self) -> list[dict[str, str]]:
        """Return the initial conversation with system and assistant prompts."""
        return [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "assistant", "content": ASSISTANT_INITIAL_PROMPT},
        ]

    def _reset(self) -> None:
        """Reset the conversation to its initial state."""
        self.conversation = self._build_initial_conversation()
        self._print_reset()

    def _get_response(self) -> str | None:
        """Stream a response from the API and return the full content."""
        try:
            response = None
            stream = self.client.responses.create(
                model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
                temperature=self._TEMPERATURE,
                max_output_tokens=self._MAX_COMPLETION_TOKENS,
                input=self.conversation,
                stream=True,
            )
            print("\n  Atlas → ", end="")
            for event in stream:
                if event.type == "response.output_text.delta":
                    print(event.delta, end="", flush=True)
                if event.type == "response.completed":
                    response = event.response.output_text
            return response
        except AuthenticationError:
            raise InvalidAPIKeyError()
        except RateLimitError:
            logger.error("Rate limit hit. Consider adding a retry with backoff.")
        except APIConnectionError:
            logger.error("Network error: could not reach OpenAI API.")
        except BadRequestError as e:
            logger.error("Bad request (check model name or token limit): %s", e)
        except APIStatusError as e:
            logger.error("API error %s: %s", e.status_code, e.message)

    def _print_welcome(self) -> None:
        """Print the branded welcome message."""
        print(f"\n{self._SEPARATOR}")
        print("  Horizon & Co. Expeditions")
        print(f"{self._SEPARATOR}")
        print("\n  Welcome. Every journey is crafted with care.")
        print(
            "\n  Meet Atlas, your dedicated travel guide from Horizon & Co. Expeditions."
        )
        print(f"\n  {ASSISTANT_INITIAL_PROMPT}")
        print("\n  (type 'quit' to exit or 'reset' to reset conversation)")
        print(f"\n{self._SEPARATOR}\n")

    def _print_farewell(self) -> None:
        """Print the branded farewell message."""
        print(f"\n{self._SEPARATOR}")
        print("  Thank you for traveling with Horizon & Co. Expeditions.")
        print(f"{self._SEPARATOR}\n")

    def _print_reset(self) -> None:
        """Print the conversation reset message."""
        print(f"\n{self._SEPARATOR}")
        print("  Starting fresh! Where would you like to explore next?")
        print(f"{self._SEPARATOR}\n")

    def run_chat(self) -> None:
        """Run the interactive chat loop."""
        self._print_welcome()
        while True:
            query = input("\n  You → ").strip()

            if query.lower() == "quit" or not query:
                self._print_farewell()
                break
            elif query.lower() == "reset":
                self._reset()
                continue

            user_msg = {"role": "user", "content": query}
            self.conversation.append(user_msg)

            response = self._get_response()
            if response is not None:
                assistant_msg = {"role": "assistant", "content": response}
                self.conversation.append(assistant_msg)
                print(f"\n\n{self._SEPARATOR}")
