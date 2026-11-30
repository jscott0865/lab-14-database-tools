# fallback_model.py
# Author: Jackson Scott


class FallbackModel:
    """Try a primary model, then use a fallback if it returns None."""

    def __init__(self, primary, fallback):
        self.primary = primary
        self.fallback = fallback

    def decide(self, instructions, history, tools):
        """Ask the primary model first, then the fallback."""
        result = self.primary.decide(instructions, history, tools)

        if result is None:
            return self.fallback.decide(instructions, history, tools)

        return result
