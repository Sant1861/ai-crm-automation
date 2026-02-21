from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
import openai
import json
import smtplib
from email.mime.text import MIMEText
import logging

from database import SessionLocal, engine, Base
import models

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI()

logging.basicConfig(filename="app.log", level=logging.INFO)

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Request schema
class LeadRequest(BaseModel):
    name: str
    email: str
    company: str

@app.post("/webhook/lead")
def process_lead(lead: LeadRequest, db: Session = Depends(get_db)):

    # Idempotency check
    existing = db.query(models.Lead).filter(models.Lead.email == lead.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Lead already exists")

    # AI Prompt
    prompt = f"""
    Classify this sales lead:
    Name: {lead.name}
    Company: {lead.company}

    Return JSON:
    {{
        "category": "Hot/Warm/Cold",
        "confidence": 0.0,
        "email_text": "Followup email"
    }}
    """

    response = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}]
    )

    result = json.loads(response.choices[0].message["content"])

    new_lead = models.Lead(
        name=lead.name,
        email=lead.email,
        company=lead.company,
        category=result["category"],
        confidence=result["confidence"],
        status="Processing"
    )

    db.add(new_lead)
    db.commit()
    db.refresh(new_lead)

    # Send Email
    try:
        msg = MIMEText(result["email_text"])
        msg["Subject"] = "Thanks for your interest!"
        msg["From"] = "your_email@gmail.com"
        msg["To"] = lead.email

        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login("your_email@gmail.com", "your_app_password")
        server.send_message(msg)
        server.quit()

        new_lead.status = "Email Sent"
        db.commit()

    except Exception as e:
        logging.error(str(e))
        new_lead.status = "Failed"
        db.commit()

    return {"message": "Lead processed", "status": new_lead.status}


@app.get("/metrics")
def metrics(db: Session = Depends(get_db)):

    total = db.query(models.Lead).count()
    hot = db.query(models.Lead).filter(models.Lead.category == "Hot").count()

    return {
        "total_leads": total,
        "hot_leads": hot
    }