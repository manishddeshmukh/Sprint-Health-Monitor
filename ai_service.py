#from openai import OpenAI

#client = OpenAI(
#    api_key=""
#)
from openai import OpenAI
#from google import genai
import streamlit as st
import requests

#client = genai.Client(
#    api_key=st.secrets[
#        "GEMINI_API_KEY"
#    ]
#)
client = OpenAI(
    api_key=st.secrets["GROQ_API_KEY"],
    base_url="https://api.groq.com/openai/v1"
)

def generate_recovery_plan(sprint_context):
    aging_stories = "\n".join([
        f"{story['id']} - {story['title']} ({story['daysOpen']} days)"
        for story in sprint_context["aging_stories"]
    ])
    prompt = f"""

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
Keep response under 400 words.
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
            model="openai/gpt-oss-20b   ",
            messages=[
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