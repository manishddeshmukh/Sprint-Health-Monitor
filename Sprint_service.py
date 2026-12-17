
import json
from turtle import done
from numpy import average
import pandas as pd

with open(
    "sprint_data_v2.json", "r"
    ) as file:

    Sprintdata = json.load(file)


with open(
    "work_items.json",
    "r"
) as file:

    work_data = json.load(file)

work_items = work_data["work_items"]

CURRENT_SPRINT = "Sprint 24"

historical_sprints = Sprintdata["historical_sprints"]
current_sprint = Sprintdata["current_sprint"]

total_story = 0

def get_current_sprint_items():

    return [

        item

        for item in work_items

        if item["sprint"] == CURRENT_SPRINT
    ]

def daily_action_items():

    current_items = get_current_sprint_items()

    actions = []

    for item in current_items:

        state = item["state"]

        priority = item["priority"]

        days_open = item["daysOpen"]

        if state == "Active" and days_open >= 5:

            actions.append(
                "Follow up with "
                + item["assignedTo"]
                + " on "
                + item["id"]
                + " ("
                + str (item["daysOpen"])
                + " days open)"
            )

        if state == "New" and priority in ["High", "Critical"]:

            actions.append(
                "Start high-priority item "
                + item["id"]
            )

        if item.get("remainingSP", 0) > 0:

            actions.append(
                item["id"]
                + " has "
                + str(item["remainingSP"])
                + " SP remaining"
            )
    print(actions)
    return actions

def developer_workload():
    current_items = get_current_sprint_items()
    max_capacity = 10
    workload = {}

    for item in current_items:
        #if item["state"] != "Done":
            developer = item["assignedTo"]
            #sp = item["storyPoints"]
            if developer not in workload:
                workload[developer] = {
                    "developer": developer,
                    "assignedSp":0,
                    "activeStories":0,
                    "newStories":0
                    
                    }
            if item["state"] == "Active":
                workload[developer]["assignedSp"] += item["storyPoints"]
                workload[developer]["activeStories"] += 1

            elif item["state"] == "New":
                workload[developer]["assignedSp"] += item["storyPoints"]
                workload[developer]["newStories"] += 1            
               
    capacity_view = []

    for developer, details in workload.items():

        if details["activeStories"] > 0:
            status = "Currently working"
        elif details["newStories"] > 0:
            status = "Work Assigned - Not Started"
        else:
            status = "No pending work"

        capacity_view.append({
            "developer":developer,
            "assignedSp":details["assignedSp"],
            "status":status

            })
        

        
    return capacity_view







def sprint_trend():
    
    historical_sprints = (Sprintdata["historical_sprints"])
    current_sprint = Sprintdata["current_sprint"]

    df = pd.DataFrame(historical_sprints)

    avg_velocity = (
        df["velocitySP"].mean()
        )

    latest_velocity = (
        current_sprint["velocitySP"]
        )
        
    
    velocity_gap = round(avg_velocity - latest_velocity,2)
    gap_percentage = (
        (avg_velocity - latest_velocity)/avg_velocity
        )*100

    if gap_percentage <=5:
        trend = "Stable"
        forecast_risk = "On Track"
    
    elif gap_percentage <= 15 :
        trend = "Slightly Declining"
        forecast_risk = "Monitor"
    else:
        trend = "Declining"
        forecast_risk = "At Risk"

    return {
        "avg_velocity": round(avg_velocity,2),
        "latest_velocity":latest_velocity,
        "velocity_gap": velocity_gap,
        "velocityTrend":trend,
        "forecast_risk":forecast_risk
        
    }

def calculate_story_count():

    current_items = (
        get_current_sprint_items()
    )
    
    
    total_storypoint = 0
    completed_sp = 0
    blocked_sp = 0
    active_sp = 0
    
    
    for story in current_items:
        #print(story["fields"])
        total_storypoint += story["storyPoints"]
        #print(total_storypoint)
       
        if story["state"] == "Done":
            completed_sp += story["storyPoints"]

        elif story["state"] == "Blocked":
            blocked_sp += story["storyPoints"]

        elif story["state"] == "Active":
            active_sp += story["storyPoints"]

     
    remaining_sp = (total_storypoint - completed_sp)
    completed_percentage = ((completed_sp/total_storypoint) * 100
    if total_storypoint > 0
    else 0)
    
    return (
        total_storypoint,
        completed_sp,
        blocked_sp,
        active_sp,
        remaining_sp,
        completed_percentage
        ) 
    
def calculate_risk(completed_percentage):
#risk = ""
    if completed_percentage < 50:
        return "High"
    elif completed_percentage <80:
        return "Medium"
    else:
        return "Low"
    
#    return risk
def find_aging_story():

    current_items = get_current_sprint_items()
    aging_stories = []

    for story in current_items:
        state = story["state"]
        days_open = story["daysOpen"]

        #ignore completed user stories
        if state == "Done":
            continue

        is_aging = False

        #New Story
        if (
            state == "New" 
            and days_open >= 3
        ):
            is_aging = True
        #Active Story
        elif (
            state == "Active" and days_open >= 5
        ):
            is_aging = True
        #Blocked story
        elif (
            state == "Blocked"
            and days_open >= 2
        ):
            is_aging = True        

        if is_aging:
            aging_stories.append({
                "id": story["id"],
                "title": story["title"],
                "state": state,
                "daysOpen": days_open
            })

    return aging_stories

def recommendations():
    (
        total_storypoint,
        completed_sp,
        blocked_sp,
        active_sp,
        remaining_sp,
        completed_percentage

    ) = calculate_story_count()

    aging_story_details = find_aging_story()
    aging_count = len(find_aging_story())
    
    recs = []

    if blocked_sp >= 10:

        recs.append("Critical blocked work detected. Immediate escalation required.")

    elif blocked_sp >= 5:

        recs.append("Blocked work detected. Review dependencies.")

    if aging_count > 0:
        recs.append("Focus on completing aging work items to reduce carryover risk.")

    if completed_percentage < 50:

        recs.append("Sprint completion is low. Consider scope reduction.")

    return {"recommendations":recs}   

def calculate_health_score():

    (
        total_storypoint,
        completed_sp,
        blocked_sp,
        active_sp,
        remaining_sp,
        completed_percentage

    ) = calculate_story_count()

    aging_story_details = find_aging_story() or []
    
    health_score = 100
    
    completion_penalty = ((remaining_sp / total_storypoint) * 20

    if total_storypoint > 0
    else 0)

    health_score -= completion_penalty

    if completed_percentage  < 50:

        health_score -= 30

    elif completed_percentage  < 75:

        health_score -= 15

    if blocked_sp > 10:

        health_score -= 25

    elif blocked_sp > 5:

        health_score -= 15

    if len(aging_story_details) > 5:

        health_score -= 20

    elif len(aging_story_details) > 2:

        health_score -= 10
    
    health_score = round(health_score,0)

    return health_score

def sprint_prediction():
    trend = sprint_trend()
    (
        total_storypoint,
        completed_sp,
        blocked_sp,
        active_sp,
        remaining_sp,
        completed_percentage
    ) = calculate_story_count()
    
    avg_velocity = trend["avg_velocity"]
    
    recent_sprints = historical_sprints[-3:]

    velocities = [
        sprint["completedSP"]
        for sprint in recent_sprints
    ]
    if not velocities:
        return {
            "predicted_completion": None,
            "unfinished_sp": None,
            "predicted_sp": None,
            "forecast_status": "Insufficient Historical Data"
        }
    average_velocity = sum(velocities) / len(velocities)
   
    if total_storypoint <= 0:
        return {
            "predicted_completion": None,
            "unfinished_sp": None,
            "predicted_sp": None,
            "forecast_status": "No Committed Work"
        }
    predicted_sp = min(
        total_storypoint,
        max(completed_sp, average_velocity)
    )
    predicted_completion = round(
        (predicted_sp / total_storypoint) * 100,
        1
    )
    unfinished_sp = round(
        max(0, total_storypoint - predicted_sp),
        1
    )
    if unfinished_sp == 0:
        forecast_status = "On Track"
    elif predicted_completion >= 90:
        forecast_status = "Minor Spillover Risk"
    else:
        forecast_status = "Delivery Risk"

    return {
        "predicted_completion": predicted_completion,
        "unfinished_sp": unfinished_sp,
        "predicted_sp": round(predicted_sp, 1),
        "forecast_status": forecast_status
    }
    

def scrum_master_email():

    (
        total_storypoint,
        completed_sp,
        blocked_sp,
        active_sp,
        remaining_sp,
        completed_percentage

    ) = calculate_story_count()
    
    aging_story_details = find_aging_story()

    if aging_story_details:
        aging_text = "\n".join(
            f"{story['id']} - {story['title']} ({story['daysOpen']} days)"
            for story in aging_story_details
        )
    else:
        aging_text = "None"

    risk = calculate_risk(completed_percentage)

    if (
        completed_percentage >= 75
        and blocked_sp == 0
     ):
        assessment = f"""
Sprint is progressing well with most committed work completed.
The primary focus should be on closing the remaining active work and minimizing carryover into the next sprint.
"""
    elif completed_percentage >= 50:

        assessment = """
Sprint progress is moderate.
Additional focus is required on remaining work items to maintain delivery confidence.
"""

    else:
        assessment = """
Sprint delivery is at risk.
Immediate attention is required to address outstanding work and improve completion rates.
"""
    actions = recommendations()["recommendations"]
    trend_data = sprint_trend()

    summary_table = f"""
{'CURRENT SPRINT STATUS':<30} {'Value':>10}
{'-' * 50}
{'Completion Percentage':<30} {completed_percentage:>9.2f}%
{'Total Story Points':<30} {total_storypoint:>10}
{'Completed Story Points':<30} {completed_sp:>10}
{'Remaining Story Points':<30} {remaining_sp:>10}
{'Blocked Story Points':<30} {blocked_sp:>10}
{'Sprint Risk':<30} {risk:>10}
"""
    velocity_table = f"""
{'VELOCITY ANALYSIS':<30} {'Value':>10}
{'-' * 50}
{'Average Velocity':<30} {trend_data['avg_velocity']:>10.2f}
{'Current Velocity':<30} {trend_data['latest_velocity']:>10}
{'Velocity Gap':<30} {trend_data['velocity_gap']:>10.2f}
{'Velocity Trend':<30} {trend_data['velocityTrend']:>10}
{'Forecast Status':<30} {trend_data['forecast_risk']:>10}
"""
    capacity_data = developer_workload()

    resource_text = "\n".join(
f"{member['developer']:<15}"
f"{member['assignedSp']:<12}"
f"{member['status']}"
for member in capacity_data
)
    resource_table = f"""
{'TEAM RESOURCE AVAILABILITY':<35}
{'-' * 50}
{'Developer':<15} {'Pending SP':<10} {'Status'}
{'-' * 50}
{resource_text}
"""
    email_body = f"""

Sprint Health Assessment

The current sprint health score is {calculate_health_score()}/100.
Current sprint status
{summary_table}
Velocity Analysis
{velocity_table}
{resource_table}

Aging Stories
{aging_text}

Recommended Actions
• {'\n• '.join(actions)}

Overall Assessment:
{assessment}

Regards,

Sprint Health Analyzer
"""

    return email_body

def executive_email():

    (
        total_storypoint,
        completed_sp,
        blocked_sp,
        active_sp,
        remaining_sp,
        completed_percentage

    ) = calculate_story_count()

    risk = calculate_risk(
        completed_percentage
    )

    aging_story_ID = (
        find_aging_story()
    )

    trend_data = sprint_trend()
       
    key_risks = []

    if blocked_sp > 0:

        key_risks.append(
            f"{blocked_sp} blocked story points are impacting delivery."
        )

    if len(aging_story_ID) > 0:

        key_risks.append(
            f"{len(aging_story_ID)} aging stories exceed the target duration."
        )

    if trend_data["velocityTrend"] == "Declining":

        key_risks.append(
            "Current velocity remains below historical averages."
        )

    leadership_actions = []

    if blocked_sp > 0:

        leadership_actions.append(
            "Review cross-team dependencies."
        )

    if len(aging_story_ID) > 0:

        leadership_actions.append(
            "Monitor backlog growth and aging work items."
        )

    if trend_data["forecast_risk"] == "At Risk":

        leadership_actions.append(
            "Prioritize blocker resolution and delivery predictability."
        )
    summary_table = f"""
{'CURRENT SPRINT STATUS':<30} {'Value':>10}
{'-' * 50}
{'Completion Percentage':<30} {completed_percentage:>9.2f}%
{'Total Story Points':<30} {total_storypoint:>10}
{'Completed Story Points':<30} {completed_sp:>10}
{'Remaining Story Points':<30} {remaining_sp:>10}
{'Blocked Story Points':<30} {blocked_sp:>10}
{'Sprint Risk':<30} {risk:>10}
"""
    velocity_table = f"""
{'VELOCITY ANALYSIS':<30} {'Value':>10}
{'-' * 50}
{'Historical Average Velocity':<30} {trend_data['avg_velocity']:>10.2f}
{'Current Velocity':<30} {trend_data['latest_velocity']:>10}
{'Velocity Gap':<30} {trend_data['velocity_gap']:>10.2f}
{'Velocity Trend':<30} {trend_data['velocityTrend']:>10}
{'Forecast Status':<30} {trend_data['forecast_risk']:>10}
"""
    email_body = f"""
Subject: Executive Sprint Health Summary

Dear Leadership Team,

EXECUTIVE OVERVIEW

Current Sprint Health Score: {calculate_health_score()}/100
Overall Risk Level: {risk}

SPRINT DELIVERY STATUS
{summary_table}

TREND ANALYSIS
{velocity_table}

KEY RISKS
• {'\n• '.join(key_risks)}

LEADERSHIP RECOMMENDATIONS
• {'\n• '.join(leadership_actions)}

OVERALL ASSESSMENT

Sprint completion is currently {completed_percentage:.2f}%.
The sprint health score is {calculate_health_score()}/100 and the overall delivery risk is rated as {risk}.
Velocity trend is currently {trend_data['velocityTrend']} with a forecast status of {trend_data['forecast_risk']}.
Management attention is recommended to improve delivery confidence and predictability.

Regards,

Sprint Health Assistant
"""

    return email_body


   
def generate_summary():

    (
        total_storypoint,
        completed_sp,
        blocked_sp,
        active_sp,
        remaining_sp,
        completed_percentage

    ) = calculate_story_count()

    risk = calculate_risk(completed_percentage)

    aging_story_ID = (find_aging_story())

    actions = (recommendations()["recommendations"])

    trend_data = sprint_trend()
    
    aging_text = "\n".join(
    [
        f"{story['id']} - "
        f"{story['title']} "
        f"({story['daysOpen']} days)"
        for story in aging_story_ID
    ]
    )

    summary = f"""

EXECUTIVE SUMMARY

Sprint Health Score:
{calculate_health_score()}/100
Overall Risk Level:
{risk}
FORECAST
Historical Average Velocity:
{trend_data['avg_velocity']}
Current Velocity:
{trend_data['latest_velocity']}
Velocity Gap:
{trend_data['velocity_gap']} story points
Forecast Status:
{trend_data['forecast_risk']}

TREND ANALYSIS

Velocity Trend:
{trend_data['velocityTrend']}
Current sprint velocity is
{trend_data['velocity_gap']} story points
below the historical average.

OBSERVATIONS

Sprint Completion:
{completed_percentage:.2f}%
Out of {total_storypoint} story points:

• Completed:
{completed_sp}
• Remaining:
{remaining_sp}
• Active:
{active_sp}
• Blocked:
{blocked_sp}

Aging Stories Detected:

{aging_text}

RECOMMENDED ACTIONS

• {'\n• '.join(actions)}

OVERALL ASSESSMENT

Sprint health score is currently
{calculate_health_score()}/100
with an overall delivery risk of
{risk}.

Velocity trend is currently
{trend_data['velocityTrend']}
and forecast status is
{trend_data['forecast_risk']}.

Management attention is recommended
to improve delivery confidence and sprint predictability.

"""

    return summary
 

def sprint_context():
    (
        total_storypoint,
        completed_sp,
        blocked_sp,
        active_sp,
        remaining_sp,
        completed_percentage

    ) = calculate_story_count()

    trend_data = sprint_trend()
    aging_story = find_aging_story()

    return {

        "health_score":calculate_health_score(),
        "risk":calculate_risk(completed_percentage),
        "completion":completed_percentage,
        "blocked_sp":blocked_sp,
        "aging_stories":aging_story,
        "velocity_trend":trend_data["velocityTrend"],
        "forecast":trend_data["forecast_risk"]

    }



def sprint_report():
    
    (
        total_storypoint,
        completed_sp,
        blocked_sp,
        active_sp,
        remaining_sp,
        completed_percentage

    ) = calculate_story_count()

    aging_story_details = find_aging_story()

    risk = calculate_risk(completed_percentage)

    trend_data = sprint_trend()

    print("\n================= Sprint Health Report =================")

    print(f"Project Health Score: {calculate_health_score()}")

    print(f"Total Story Points: {total_storypoint}")

    print(f"Completed Story Points: {completed_sp}")

    print(f"Completion Percentage: {completed_percentage:.2f}%")

    print(f"Blocked Story Points: {blocked_sp}")

    print(f"Active Story Points: {active_sp}")

    print(f"Remaining Story Points: {remaining_sp}")

    print(f"Sprint Risk: {risk}")

    print(f"Velocity Trend: {trend_data['velocityTrend']}")

    print(f"Forecast Status: {trend_data['forecast_risk']}")

    print(f"Historical Average Velocity: {trend_data['avg_velocity']}")

    print(f"Current Velocity: {trend_data['latest_velocity']}")

    print(f"Velocity Gap: {trend_data['velocity_gap']}")

    print(f"Recommendations:")

    for rec in recommendations()["recommendations"]:

        print(
            f" - {rec}"
        )

    print(f"Aging Stories: {', '.join(aging_story_details)}")

   
    
if __name__ == "__main__":
    sprint_report()
    
   