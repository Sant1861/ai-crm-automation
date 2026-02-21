# AI-Powered Lead Automation System

## Overview
This project demonstrates an AI-first CRM automation workflow.

When a lead is received via webhook:
- The system stores it in a database
- Uses an LLM to classify lead quality (Hot/Warm/Cold)
- Generates a personalized follow-up email
- Sends the email automatically
- Tracks operational metrics

## Features
- Webhook-based lead ingestion
- Idempotency (no duplicate leads)
- LLM classification
- Auto email generation
- SQLite storage
- Metrics endpoint
- Logging

## Tech Stack
- FastAPI
- SQLAlchemy
- SQLite
- OpenAI API
- SMTP Email

## Run Locally

pip install -r requirements.txt
uvicorn main:app --reload