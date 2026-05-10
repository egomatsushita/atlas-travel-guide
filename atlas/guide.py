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
from atlas.settings import MAX_COMPLETION_TOKENS, TEMPERATURE

logger = logging.getLogger(__name__)


class AtlasGuide:
    _SEPARATOR = "-" * 90

    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise MissingAPIKeyError()

        self.client: OpenAI = OpenAI(api_key=api_key)
        self.conversation: list[dict[str, str]] = self._build_initial_conversation()

    def _build_initial_conversation(self) -> list[dict[str, str]]:
        return [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "assistant", "content": ASSISTANT_INITIAL_PROMPT},
        ]

    def _reset(self) -> None:
        self.conversation = self._build_initial_conversation()
        self._print_reset()

    def _get_response(self) -> str | None:
        try:
            response = self.client.chat.completions.create(
                model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
                temperature=TEMPERATURE,
                max_completion_tokens=MAX_COMPLETION_TOKENS,
                messages=self.conversation,
            )
            return response.choices[0].message.content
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
        print(f"\n{self._SEPARATOR}")
        print("  Thank you for traveling with Horizon & Co. Expeditions.")
        print(f"{self._SEPARATOR}\n")

    def _print_reset(self) -> None:
        print(f"\n{self._SEPARATOR}")
        print(f"Conversation reset. {ASSISTANT_INITIAL_PROMPT}")
        print(f"{self._SEPARATOR}\n")

    def run_chat(self) -> None:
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
                print(f"\n  Atlas → {response}\n")
                print(self._SEPARATOR)
