from google import genai  # type: ignore
from config import GEMINI_API_KEY, TEMPERATURE
from database import init_db, save_chat, get_chat_history, save_summary, get_latest_summary, get_all_summaries
import uuid

# Initialize DB
init_db()

SESSION_ID = str(uuid.uuid4())

client = genai.Client(
    api_key=GEMINI_API_KEY,
)

tools = [
    {
        "type": "google_search",
    },
]

generation_config = {
    "temperature": TEMPERATURE,
    "max_output_tokens": 65536,
    "top_p": 0.95
}

# RECENT MEMORY

def build_recent_memory(limit: int=10):
    history = get_chat_history(SESSION_ID)        

    history = history[-limit:]

    memory = ""
    for user, bot in history:
        memory += f"User: {user}\nAssistant: {bot}\n"

    return memory

# SUMMARY GENERATION

def generate_summary(history_text):
    prompt = f"""
Summarize the following conversation into a long-term memory.

Focus on:
- User preferences
- Important facts
- Ongoing topics
- Decisions made

Conversation:
{history_text}

Summary:
"""

    interaction = client.interactions.create(
        model="gemma-4-26b-a4b-it",
        input=prompt
    )

    return interaction.output_text     #type:ignore


# SUMMARY UPDATE

def maybe_update_summary():
    history = get_chat_history(SESSION_ID)

    if len(history) > 0:
        full_text = ""

        for user, bot in history:
            full_text += f"User: {user}\nAssistant: {bot}\n"

        summary = generate_summary(full_text)
        save_summary(SESSION_ID, summary)        #type:ignore



# MAIN CHAT FUNCTION

def ask_gemini(user_prompt):

    

    summary = get_latest_summary(SESSION_ID)
    recent_memory = build_recent_memory()

    full_input = f"""
You are a helpful chatbot with long-term memory.

=== LONG-TERM MEMORY ===
{summary}

=== RECENT CONVERSATION ===
{recent_memory}

=== CURRENT USER MESSAGE ===
User: {user_prompt}
Assistant:
"""

    interaction = client.interactions.create(
        model="gemma-4-26b-a4b-it",
        input=full_input,
        tools=tools,
        generation_config=generation_config,
    )

    response = interaction.output_text  #type:ignore

    save_chat(SESSION_ID, user_prompt, response)     #type:ignore

    maybe_update_summary()

    return response


# HISTORY 

def show_history():
    
    history = get_chat_history(SESSION_ID)

    print("\n===== CHAT HISTORY =====\n")

    if not history:
        print("No chats found.")
        return

    for question, answer in history:
        print(f"Q: {question}")
        print(f"A: {answer}")
        print("-" * 50)


# LATEST SUMMARY


def show_summary():

    summary = get_latest_summary(SESSION_ID)

    print("\n===== LATEST MEMORY SUMMARY =====\n")

    if summary:
        print(summary)
    else:
        print("No summary available.")

# ALL SUMMARIES

def show_all_summaries():

    summaries = get_all_summaries()

    print("\n===== ALL SUMMARIES =====\n")

    if not summaries:
        print("No summaries available.")
        return

    for summary_id, summary, created_at in summaries:

        print(f"Summary #{summary_id}")
        print(f"Created At: {created_at}")
        print(summary)

        print("-" * 80)

# CLI LOOP

if __name__ == "__main__":

    print("Chatbot Started (Memory + Summary Enabled)")
    print("Commands:")
    print("history    -> show chat history (current session)")
    print("summary    -> latest memory summary (current session)")
    print("summaries  -> all stored summaries (all sessions)")
    print("exit       -> quit\n")

    while True:
        user_input = input("You: ").strip()

        if not user_input:
            continue

        cmd = user_input.lower()

        if cmd == "exit":
            break

        if cmd == "history":
            show_history()
            continue

        if cmd == "summary":
            show_summary()
            continue

        if cmd == "summaries":
            show_all_summaries()
            continue

        try:
            reply = ask_gemini(user_input)
            print(f"\nBot: {reply}\n")

        except Exception as e:
            print(f"\nError: {e}\n")