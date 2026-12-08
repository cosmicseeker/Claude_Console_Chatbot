# Claude Console Chatbot

A console chatbot built with the **Claude Agent SDK**. You type a question,
Claude answers, and the conversation continues until you quit. The bot
remembers earlier turns because the whole chat runs in one `ClaudeSDKClient`
session.

## Algorithm

| Step | What happens | Function |
|------|--------------|----------|
| 1 | Get input from the user | `get_user_input()` |
| 2 | Prepare the message object | `build_message()` |
| 3 | Invoke the LLM | `invoke_llm()` |
| 4 | Print the question and answer in the console | `print_conversation()` |
| 5 | Quit on `exit` / `quit` / `bye` or Ctrl+C | `main()` |

## Setup

```powershell
cd Claude_Console_Chatbot
python -m venv .venv
.venv\Scripts\Activate.ps1          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env              # optional: add ANTHROPIC_API_KEY (else your Claude login is used)
```

## Run

```powershell
python console_chatbot.py
```

Sample session:

```
Claude Console Chatbot (Claude Agent SDK)
Model: claude-haiku-5-5   Auth: Claude login
Type 'exit', 'quit' or 'bye' to end.

You: My name is Sai.
Bot: Hi Sai, nice to meet you! How can I help you today?

You: What is my name? One word.
Bot: Sai

You: bye
Bot: Goodbye!
```

## Configuration (`.env`)

| Variable | Required | Purpose |
|----------|----------|---------|
| `ANTHROPIC_API_KEY` | No | Your Anthropic API key. If it isn't set, the SDK signs in with your Claude login. |
| `COURSE_MODEL` | No | Pin a model, e.g. `claude-haiku-5-5`. Leave it blank to use the SDK default. |

The bot runs with no tools and ignores project settings (`tools=[]`,
`setting_sources=[]`), so it can only chat. It can't read files or run commands.
