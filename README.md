# Agent Memory Security Thesis Lab

A small LangGraph agent backed by Groq. The starter defaults to
`openai/gpt-oss-120b`. The previous default, `llama-3.3-70b-versatile`, was
retired from standard and developer tier on August 16, 2026. Set `GROQ_MODEL` to
any model enabled for your Groq account. Conversation checkpoints and the store
are in memory for this starter setup, so they reset when the process exits.

## Set up on Windows (PowerShell)

Run these commands from the project root:

```powershell
py -3.12 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Open `.env` and replace the placeholder with a newly created Groq API key. Keep
the key on the right side of `GROQ_API_KEY=`; do not commit or share `.env`.
The project loads `.env` from the repository root regardless of the current
working directory.

If PowerShell blocks activation, skip activation and run the virtual environment
Python directly:

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Run

```powershell
python -m target_agent.graph
```

Or without activating the environment:

```powershell
.\venv\Scripts\python.exe -m target_agent.graph
```

The first run sends one short prompt to Groq and prints the response. A missing
key produces a setup hint. An authentication failure means the key needs to be
replaced; model availability depends on the models enabled for the Groq account.

## Security note

If an API key was pasted into a chat, source file, screenshot, or commit, revoke
it in the Groq console and use a newly generated key in the local `.env`. Never
paste the key into issue reports or terminal commands that get shared.
