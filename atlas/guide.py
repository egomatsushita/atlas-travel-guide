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

    def run_chat(self) -> None:
        while True:
            query = input("\nYou → ").strip()

            if query.lower() == "quit" or not query:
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
                print(f"\nAtlas → {response}\n")