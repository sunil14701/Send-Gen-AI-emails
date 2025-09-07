from fastapi import FastAPI
from pydantic import BaseModel
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.schema import HumanMessage
import os, smtplib
from email.mime.text import MIMEText
from fastapi.middleware.cors import CORSMiddleware
import yaml
import time


with open("config.yaml", "r") as f:
    config = yaml.safe_load(f) or {}

# Load Gemini API key
# GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_API_KEY = config["GEMINI_API_KEY"]

# LangChain Gemini LLM
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    google_api_key=GEMINI_API_KEY
)

# Gmail credentials (set as env vars)
# GMAIL_USER = os.getenv("GMAIL_USER")        # your Gmail address
# GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD")  # 16-char app password
GMAIL_USER = config["emial_creds"]["sender_email"]  
GMAIL_APP_PASSWORD =  config["emial_creds"]["APP_PASSWORD"] 

# FastAPI app
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # or restrict to your ngrok URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# Request body schema
class EmailRequest(BaseModel):
    prompt: str
    to: str
    subject: str

def send_email_smtp(to, subject, body):
    msg = MIMEText(body, "plain")
    msg["Subject"] = subject
    msg["From"] = GMAIL_USER
    msg["To"] = to

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(GMAIL_USER, GMAIL_APP_PASSWORD)
        server.sendmail(GMAIL_USER, [to], msg.as_string())

@app.post("/send-email")
async def send_email(req: EmailRequest):
    start =  time.time()
    # 1. Generate email body using Gemini (force it to keep it short + simple)
    prompt = f"""
    Write only the final email body (no explanations, no templates, no guides).
    Keep it professional and concise. add more lines as you want that suits the email.
    if there is a question in prompt then answer it in email."""
    
    prompt += f"""
    Subject: {req.subject}
    Recipient: {req.to}
    Request: {req.prompt}
    """

    response = llm.invoke([HumanMessage(content=prompt)])
    email_body = response.content.strip()

    # 2. Send via SMTP
    send_email_smtp(req.to, req.subject, email_body)
    end = time.time()

    return {
        "status": "Email sent successfully",
        "generated_email": email_body,
        "time_taken": f"{end - start:.2f} seconds"
    }

# curl -X POST "http://127.0.0.1:8000/send-email" \

# curl -X POST "https://12a49d35f8a7.ngrok-free.app/send-email" \
# -H "Content-Type: application/json" \
# -d '{
#   "prompt": "write an professional email to thank sunil kumar for purchasing my soap from our shop. shop owner name is kalu kalia",
#   "to": "sunilkumarcodes@gmail.com",
#   "subject": "Thank You for Your Purchase"
# }'
