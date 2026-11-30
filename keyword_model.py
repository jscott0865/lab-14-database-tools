
# keyword_model.py
# Author: Jackson Scott

import re


class KeywordModel:
    """A stand-in model that decides with keyword rules. It needs no AI."""

    def decide(self, instructions, history, tools):
        """Return a reply or a tool request, based on the last message."""

        last = history[-1]

        if last["role"] == "tool":
            return {"text": last["content"]}

        text = last["content"]
        lower = text.lower()

        ticket_match = re.search(r"\bR\d+\b", text, re.IGNORECASE)
        date_match = re.search(r"\b\d{4}-\d{2}-\d{2}\b", text)

        if (
            "pickup" in lower
            and ("change" in lower or "instead" in lower)
            and ticket_match
            and date_match
        ):
            return {
                "tool": "request_pickup_change",
                "arguments": {
                    "ticket_id": ticket_match.group().upper(),
                    "new_date": date_match.group(),
                },
            }

        if ticket_match:
            return {
                "tool": "look_up_repair",
                "arguments": {"ticket_id": ticket_match.group().upper()},
            }

        parts = [
            "inner tube",
            "brake pads",
            "chain",
            "bike tire",
            "bike seat",
        ]

        for part in parts:
            if part in lower:
                return {
                    "tool": "check_part",
                    "arguments": {"name": part},
                }

        if "hello" in lower or "hi" in lower:
            return {
                "text": "Hello! How can I help with your bike repair today?"
            }

        return {
            "text": (
                "I can look up a repair or check parts. "
                "What would you like help with?"
            )
        }
