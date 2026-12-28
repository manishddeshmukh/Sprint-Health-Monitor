#from openai import OpenAI

#client = OpenAI(
#    api_key=""
#)
from openai import OpenAI
#from google import genai

import streamlit as st
import requests
import json
from groq import Groq

#client = genai.Client(
#    api_key=st.secrets[
#        "GEMINI_API_KEY"
#    ]
#)
client = Groq(
    api_key=st.secrets["GROQ_API_KEY"],
   #base_url="https://api.groq.com/openai/v1"
)

def generate_recovery_plan(sprint_context):
    aging_stories = "\n".join([
        f"{story['id']} - {story['title']} ({story['daysOpen']} days)"
        for story in sprint_context["aging_stories"]
    ])
    prompt = f"""

Analyze the following sprint data:
{json.dumps(sprint_context, indent=2)}

Generate a practical Sprint Recovery Plan.

Include:

1. Root Cause Investigation
   Identify confirmed risks and possible causes.
2. Leadership Escalations
   Identify issues requiring management decisions.
2. Expected Impact Without Intervention
   Explain potential delivery consequences.
Important rules:
- Use only the provided sprint data.
- Never recommend completed work items.
- Do not invent blockers or dependencies.
- Do not assume aging means no progress.
- Distinguish confirmed facts from possible risks.
- Avoid generic recommendations.
- Keep the response under 400 words.

Current Sprint:

Health Score:{sprint_context['health_score']}
Risk:{sprint_context['risk']}
Completion:{sprint_context['completion']:.2f}%
Blocked Story Points:{sprint_context['blocked_sp']}
Velocity Trend:{sprint_context['velocity_trend']}
Forecast:{sprint_context['forecast']}
Aging Stories:{sprint_context['aging_stories']}

Provide:

1. Root Cause Analysis
2. Focus only on Active and Blocked stories. Never recommend stories already marked as Done. Requiring Immediate Attention
3. Actions for Tomorrow's Daily Scrum
4. Leadership Escalations Required
5. Expected Impact If No Action Is Taken

Keep the response concise, practical, and action-oriented.
"""

    #response = client.chat.completions.create(
    # commented out for ollama
    #response = requests.post(
    #    "http://localhost:11434/api/generate",

    #    json={
    #        "model": "llama3",
    #        "prompt": prompt,
    #        "stream": False
    #    },
    #    timeout=300
    #)
    try:

    #    response = client.models.generate_content(
    #        model="gemini-3.8-flash",
    #        contents=prompt
    #    )
    
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
            {
                "role": "system",
                "content": ("You are a data-grounded Agile Delivery Advisor.")
            },
            {
                "role": "user",
                "content": prompt
            }
            ],
            temperature=0.3
        )

        return response.choices[0].message.content

        #return response.text

    except Exception as e:

        return f"Error: {str(e)}"   

def investigate_work_item(item, developer_update):
    if not developer_update.strip():
        return "Please enter the latest developer update."
    prompt = (
        "Analyze this work item and the latest developer update.\n\n"
        "WORK ITEM DATA:\n"
        + json.dumps(item, indent=2)
        + "\n\nLATEST DEVELOPER UPDATE:\n"
        + developer_update
        + "\n\nProvide the following:\n"
        "1. Confirmed Facts\n"
        "2. Potential Delivery Impact\n"
        "3. Recommended Next Action\n"
        "4. Questions Requiring Clarification\n"
        "5. Suggested Follow-up Checkpoint\n\n"
        "Rules:\n"
        "- Use only the supplied work-item data and update.\n"
        "- Do not invent blockers, dependencies, or completion dates.\n"
        "- Clearly distinguish reported information from verified data.\n"
        "- Do not assume aging means no progress.\n"
        "- Keep the response under 250 words.\n"
        "- Make recommendations practical and specific."
    )
    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a data-grounded Agile "
                    "Delivery Investigation Assistant."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2
    )
    return response.choices[0].message.content