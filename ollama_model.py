# ollama_model.py
# Author: Jackson Scott

from ollama import ResponseError, chat

MAX_MESSAGES = 20


class OllamaModel:
    """A real AI model that runs on this computer through Ollama."""

    def __init__(self, model_name):
        """Remember which model to ask."""
        self.model_name = model_name

    def reply(self, instructions, history):
        """Send the instructions and the conversation to the model. Return its reply."""
        messages = [{"role": "system", "content": instructions}]
        messages = messages + history

        try:
            response = chat(model=self.model_name, messages=messages)
            print("MODEL TOOL CALLS:", response.message.tool_calls)
        except ConnectionError:
            return None
        except ResponseError:
            return None

        return response.message.content

    def decide(self, instructions, history, tools):
        """Send the conversation and explicit tool schemas to Ollama."""
        messages = [{"role": "system", "content": instructions}]

        for message in history[-MAX_MESSAGES:]:
            if message["role"] == "tool":
                messages = messages + self.tool_messages(message)
            else:
                messages.append(message)

        tool_schemas = [
            {
                "type": "function",
                "function": {
                    "name": "look_up_order",
                    "description": "Look up the shipping status and address of an order.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "order_id": {
                                "type": "string",
                                "description": "The customer's order ID, such as A101.",
                            }
                        },
                        "required": ["order_id"],
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "check_stock",
                    "description": "Check whether a product is in stock.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "item": {
                                "type": "string",
                                "description": "The product name, such as day pack.",
                            }
                        },
                        "required": ["item"],
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "request_address_change",
                    "description": "Submit a customer's shipping address change for staff review.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "order_id": {
                                "type": "string",
                                "description": "The customer's order ID.",
                            },
                            "new_address": {
                                "type": "string",
                                "description": "The full new shipping address.",
                            },
                        },
                        "required": ["order_id", "new_address"],
                    },
                },
            },
        ]

        try:
            response = chat(
                model=self.model_name,
                messages=messages,
                tools=tool_schemas,
                think=False,
            )
        except ConnectionError as error:
            print(f"Ollama connection error: {error}")
            return None
        except ResponseError as error:
            print(f"Ollama response error: {error}")
            return None

        if response.message.tool_calls:
            call = response.message.tool_calls[0]
            return {
                "tool": call.function.name,
                "arguments": call.function.arguments,
            }

        return {"text": response.message.content}

    def tool_messages(self, message):
        """Turn one tool entry into the two messages Ollama expects."""
        name = message["tool_name"]
        request = {
            "function": {
                "name": name,
                "arguments": message["arguments"],
            }
        }

        return [
            {
                "role": "assistant",
                "content": "",
                "tool_calls": [request],
            },
            {
                "role": "tool",
                "tool_name": name,
                "content": message["content"],
            },
        ]
