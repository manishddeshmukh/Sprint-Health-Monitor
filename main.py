#main.py
import json


from fastapi import FastAPI
from Sprint_service import (
    total_storypoint,
    completed_sp,
    blocked_sp,
    active_sp,
    remaining_sp,
    calculate_story_count,
    calculate_risk,
    find_aging_story,
    completed_percentage,
    aging_story_ID,
    recommendations,
    calculate_health_score,
    generate_summary,
    sprint_trend,
    Sprintdata,
    scrum_master_email,
    executive_email

    )
app = FastAPI()

with open(
    "ado_response.json", "r"
    ) as file:

    data = json.load(file)

userstory = data['value']

@app.get("/")
def home():

    return {
        "message": "Sprint Risk Monitor"
    }

@app.get("/aging-stories")

def aging_stories():

    return {
        "agingStories":
        find_aging_story(userstory)
    }

@app.get("/risk")

def risk():
    # (
      
    #     total_storypoint,
    #     completed_sp,
    #     blocked_sp,
    #     active_sp,
    #     remaining_sp,
    #     completed_percentage
    # ) = calculate_story_count(userstory)

    return {

        "completionPercentage":
        round(completed_percentage,2),

        "risk":
        calculate_risk(
            completed_percentage
        )
    }


@app.get("/recommendations")
def get_recommendations():

    return {

        "recommendations":
        recommendations()
    }



@app.get("/health")

def health():
    
    return {

        "totalStoryPoints":
        total_storypoint,

        "completedStoryPoints":
        completed_sp,

        "blockedStoryPoints":
        blocked_sp,

        "activeStoryPoints":
        active_sp,

        "remainingStoryPoints":
        remaining_sp,

        "completionPercentage":
        round(completed_percentage, 2),

        "risk":
        calculate_risk(completed_percentage),

        "agingStories":
        aging_story_ID
    }

@app.get("/score")
def health_score():

    return {
            "Sprint Health Score": calculate_health_score()
        }

@app.get("/forecast")
def forecast():

    return sprint_trend(Sprintdata)

@app.get("/summary")
def summary():

    return {
        "Summary":generate_summary()
        }

@app.get("/scrum-master-email")
def email():

    return {
        "email":
        scrum_master_email()
    }   
    
@app.get("/executive-email")
def executive_summary_email():

    return {
        "email":
        executive_email()
    }