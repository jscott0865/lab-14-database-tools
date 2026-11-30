# main.py
# Author: Jackson Scott

from agent import SupportChatbot
from database import (
    all_repairs,
    approve_request,
    create_tables,
    reject_request,
    waiting_requests,
)
from ollama_model import OllamaModel
from settings import DB_FILE, INSTRUCTIONS, MODEL_NAME
from tools import SpokewellTools

create_tables(DB_FILE)

bot = SupportChatbot(
    "Spokewell", INSTRUCTIONS, SpokewellTools(DB_FILE), OllamaModel(MODEL_NAME)
)

print("Type a message, or type quit to stop.")
user_message = input("You: ")

while user_message != "quit":
    print(f"{bot.name}: {bot.respond(user_message)}")
    user_message = input("You: ")

print(f"Messages in this conversation: {len(bot.history)}")

print("Staff review")
for request in waiting_requests(DB_FILE):
    number = request["number"]
    print(f"Request {number}: repair {request['ticket_id']} to {request['new_date']}")
    answer = input("Approve? yes or no: ")

    if answer == "yes":
        print(approve_request(DB_FILE, number))
    elif answer == "no":
        print(reject_request(DB_FILE, number))
    else:
        print(f"Request {number} is still waiting.")

print("Repair records")
for repair in all_repairs(DB_FILE):
    print(
        repair["ticket_id"],
        repair["customer"],
        repair["bike"],
        repair["status"],
        repair["pickup_date"],
    )
