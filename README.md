# Shop Order Agent

An AI agent that reads WhatsApp-style shop orders, checks stock, drafts
confirmation replies and updates stock. The think-act-observe loop is written
by me in `agent.py`. A human must approve every action that saves or changes data.

## Run locally
1. `pip install -r requirements.txt`
2. Copy `.env.example` to `.env` and add your Groq API key
3. `streamlit run app.py`

## Deploy on Streamlit Cloud
Push to GitHub, create the app, then add `GROQ_API_KEY = "your_key"` under
App settings > Secrets.

## Tools
read_orders, check_stock, save_draft (approval), update_stock (approval)

## Safety
- Step limit of 15
- Human approval before any write
- Full step log on screen
- API key only in `.env` or Streamlit secrets
