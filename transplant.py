#!/usr/bin/env python
# -*- coding: utf-8 -*-

import json
import uuid
import time
import re

# --- CONFIGURATION ---
INPUT_FILE = "Mayasample.txt"
OUTPUT_FILE = "Import_Maya.json"
CHAT_TITLE = "Maya's Full Imported History"
MODEL_NAME = "dolphin-llama3:8b-256k-v2.9-q6_K"
USER_ID = "bb0d17ca-cf54-4795-8ac9-9968f8654eb1" # From your sample, can be a placeholder

# --- MAIN SCRIPT LOGIC ---

def create_chat_transplant(input_file, output_file):
    """Reads a raw text history and converts it into an Open WebUI JSON import file."""

    print(f"Starting transplant from {input_file}...")

    with open(input_file, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Pre-process the text: Remove the optional Windsurf header
    # This pattern is more robust to variations in newlines and ensures it only matches at the start
    header_pattern = r"^(?:# Cascade Chat Conversation[\s\S]*?_\n{1,2})?"
    content = re.sub(header_pattern, '', content).strip()

    # 2. Split the conversation into segments based on headers
    # This will split the string into parts like ['User Input\nContent', 'Planner Response\nContent', ...]
    segments = re.split(r"### (User Input|Planner Response)\s*\n", content)

    # The first segment might be empty if the file starts directly with a header
    # or it might contain some preamble text that we should ignore if it's not a message
    # We start processing from the second element, as split will put the captured group at index 1
    
    parsed_turns = []
    # segments[0] is either empty or preamble before the first ###
    # segments[1] is the role of the first message
    # segments[2] is the content of the first message
    # and so on...
    
    # Ensure we have at least a role and content for the first message
    if len(segments) > 2 and segments[1] and segments[2]:
        # The split pattern puts the captured group (role) and then the content
        # So we iterate through the segments in pairs (role, content)
        for i in range(1, len(segments), 2):
            if i + 1 < len(segments):
                role_str = segments[i].strip()
                msg_content = segments[i+1].strip()
                if role_str and msg_content: # Ensure both are not empty
                    parsed_turns.append((role_str, msg_content))

    if not parsed_turns:
        print("Error: No conversational turns found after splitting. Check the input file format.")
        return

    print(f"Found {len(parsed_turns)} conversational turns to process.")

    # 3. Build the message objects
    messages = []
    message_map = {}
    parent_id = None
    current_timestamp = int(time.time())

    for i, (role_str, msg_content) in enumerate(parsed_turns):
        msg_id = str(uuid.uuid4())
        role = "user" if role_str == "User Input" else "assistant"
        
        message_obj = {
            "id": msg_id,
            "parentId": parent_id,
            "childrenIds": [],
            "role": role,
            "content": msg_content.strip(),
            "model": MODEL_NAME if role == 'assistant' else '',
            "timestamp": current_timestamp + i, # Simple incrementing timestamp
            "done": True if role == 'assistant' else False,
        }

        # Link children to parent
        if parent_id and parent_id in message_map:
            message_map[parent_id]["childrenIds"].append(msg_id)

        messages.append(message_obj)
        message_map[msg_id] = message_obj
        parent_id = msg_id

    # 4. Assemble the final JSON structure
    chat_id = str(uuid.uuid4())
    final_json_structure = [
        {
            "id": chat_id,
            "user_id": USER_ID,
            "title": CHAT_TITLE,
            "chat": {
                "id": chat_id,
                "title": CHAT_TITLE,
                "models": [MODEL_NAME],
                "history": {
                    "messages": {msg["id"]: msg for msg in messages},
                    "currentId": parent_id # The ID of the very last message
                },
                "messages": messages,
                "timestamp": messages[0]["timestamp"] * 1000 if messages else int(time.time()) * 1000
            },
            "updated_at": current_timestamp + len(parsed_turns),
            "created_at": current_timestamp,
            "archived": False
        }
    ]

    # 5. Write the output file
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(final_json_structure, f, indent=4)

    print(f"\nSuccess! Brain surgery complete.")
    print(f"Transplanted history saved to: {output_file}")
    print("You can now import this file in Open WebUI settings.")


if __name__ == "__main__":
    create_chat_transplant(INPUT_FILE, OUTPUT_FILE)