
import json
from numpy import average
from pathlib import Path
import pandas as pd

# with open(
#     "sprint_data_recoveryafterBlockers.json", "r"
#     ) as file:

#     Sprintdata = json.load(file)
# with open(
#     "work_items_recoveryafterBlockers.json",
#     "r"
# ) as file:

#     work_data = json.load(file)

BASE_PATH = Path(__file__).parent / "Test_Data"
SCENARIOS = {
    "Normal Sprint": "healthy_near_complete",
    "Low Completion": "low_completion",
    "Critical Blockers": "critical_blockers",
    "Recovery after Blockers":"recoveryafterBlockers",
    "Scope Creep": "scope_creep",
    "All Completed": "all_complete"
}


def load_scenario(scenario_name):
    if scenario_name not in SCENARIOS.values():
        raise ValueError("Invalid scenario selected")
    
    sprint_file = BASE_PATH / f"sprint_data_{scenario_name}.json"
    work_file = BASE_PATH / f"work_items_{scenario_name}.json"

    with open(sprint_file, encoding="utf-8") as file:
        sprint_data = json.load(file)
    
    with open(work_file, encoding="utf-8") as file:
        work_data = json.load(file)    

    return sprint_data, work_data["work_items"]

#work_items = work_data["work_items"]
# Default data for backward compatibility
Sprintdata, work_items = load_scenario("healthy_near_complete")
CURRENT_SPRINT = "Sprint 24"
historical_sprints = Sprintdata["historical_sprints"]
current_sprint = Sprintdata["current_sprint"]

total_story = 0

def get_current_sprint_items(items=None,sprint_name=None):

    if items is None:
        items = work_items
    if sprint_name is None:
        sprint_name = CURRENT_SPRINT

    if sprint_name is None:
        sprint_name = CURRENT_SPRINT

    return [
        item
        for item in items
        if item.get("sprint") == sprint_name
    ]

def get_historical_open_items(items=None,sprint_name=None):
    if items is None:
        items = work_items
    if sprint_name is None:
        sprint_name = CURRENT_SPRINT
    historical_items = []
    current_ids = {item["id"]
        for item in get_current_sprint_items()
    }
    for item in work_items:
        if item["sprint"] == CURRENT_SPRINT:
            continue
        if item["state"] == "Done":
            continue
        if item["id"] in current_ids:
            continue
        historical_items.append(item)
    return historical_items

def scope_change_analysis(sprint_data=None):
    if sprint_data is None:
        sprint_data = Sprintdata
    sprint = sprint_data["current_sprint"]
    
    current_scope = sprint.get("committedSP", 0)
    added_sp = sprint.get("addedSP", 0)
    removed_sp = sprint.get("removedSP", 0)
    net_change = added_sp - removed_sp
    original_scope = current_scope - net_change
    
    if original_scope > 0:
        scope_growth = round((net_change / original_scope) * 100,1
        )
    else:
        scope_growth = 0
    if net_change > 0:
        status = "Scope Increased"
    elif net_change < 0:
        status = "Scope Reduced"
    else:
        status = "No Scope Change"
    return {
        "original_scope": original_scope,
        "current_scope": current_scope,
        "added_sp": added_sp,
        "removed_sp": removed_sp,
        "net_change": net_change,
        "scope_growth": scope_growth,
        "status": status
    }

def daily_action_items(items=None):
    if items is None:
        items = work_items
    
    current_items = get_current_sprint_items(items)

    actions = []

    for item in current_items:
       
        if item["state"] == "Done":
            continue
        state = item["state"]
        priority = item["priority"]
        days_open = item["daysOpen"]


        remaining_sp = item.get("remainingSP", item["storyPoints"])

        if state == "Blocked":
            observation = "Blocked since " + str(days_open) + " days"
            recommendations = "Escalate blocker and resolve dependencies"
        elif item["type"] == "Bug" and priority == "Critical":
            observation = "Critical Defect"
            recommendations = "Prioritize defect resolution"
        elif state == "Active" and days_open >= 5:
            observation = "Open since " + str(days_open) + " days"
            recommendations = "Follow up with developer and review completion plan"
        elif state == "New" and priority in ["High", "Critical"]:
            observation = "High priority item not started/assigned"
            recommendations = "Review assignment and start development"
        elif remaining_sp >= 5:
            observation = "Significant remaining work"
            recommendations = "Review remaining scope and delivery plan"
        else:
            observation = "Pending work"
            recommendations = "Review progress during Daily Scrum call"
        actions.append({
            "Work Item": item["id"],
            "Owner": item["assignedTo"],
            "Remaining SP": remaining_sp,
            "Observation": observation,
            "Recommended Action": recommendations
        })

    #print(actions)
    return actions

def historical_management_actions(items=None):
    if items is None:
        items = work_items
    historical_items = get_historical_open_items()
    actions = []
    for item in historical_items:
        if (
            item["type"] == "Bug" 
            and item["priority"] == "Critical"
        ):
            priority = "Critical"
            recommendation = (
                "Review unresolved critical defect with "
                + item["assignedTo"]
                + ". Confirm its current impact, "
                "blockers, and escalation requirements."
            )
        else:
            priority = "High"
            recommendation = (
                "Follow up with "
                + item["assignedTo"]
                + " to confirm the current status "
                "and decide whether the item should "
                "be carried into the current sprint."
            )
        actions.append({

            "Work Item": item["id"],
            "Original Sprint": item["sprint"],
            "Owner": item["assignedTo"],
            "Priority": priority,
            "Days Open": item["daysOpen"],
            "Management Action": recommendation

        })

    return actions



def management_action_plan(items=None):
    if items is None:
        items = work_items

    actions = daily_action_items(items)
    current_items = get_current_sprint_items(items)

    items_by_id = {
        item["id"]: item
        for item in current_items                   
    }
    management_actions = []

    for action in actions:
        work_id = action["Work Item"]
        item = items_by_id.get(work_id)

        if item is None:
            continue
        state = item["state"]
        priority = item["priority"]
        days_open = item["daysOpen"]
        owner = item["assignedTo"]
        remaining_sp = action["Remaining SP"]

        if state == "Done":
            continue
               
        if item["type"] == "Bug" and priority == "Critical":
            rank = 1
            level = "🔴 Critical"
            observation = "Blocked for " + str(days_open) + " days"
            next_action = (
                "Review defect " + work_id
                + " with " + owner
                + ". Confirm impact, blockers, and resolution plan."
            )
            outcome = "Confirmed defect resolution plan"

        elif state == "Blocked":
            rank = 1
            level = "P1 Critical"
            observation = (
                "Blocked for " + str(days_open) + " days"
            )
            next_action = (
                "Investigate blocker with " + owner
                + " and escalate unresolved dependencies."
            )
            outcome = "Blocker resolution plan"
        
        elif state == "Active" and days_open >= 5:
            rank = 2
            level = "🔴 High"
            observation = "Active for " + str(days_open) + " days"
            next_action = (
                "Follow up with " + owner + " to verify progress, identify possible dependencies, and confirm remaining effort."
            )
            outcome = "Realistic completion plan"
        elif state == "New" and "priority" in ["High", "Critical"]:
            rank =3
            level = "🟠 High"
            observation = "High-priority work not started"
            next_action = ("Review priority and assignment with " +
                owner + ". Confirm when development can start."
            )
            outcome = "Confirmed development start plan"
        elif remaining_sp >= 5:
            rank = 4
            level = "🟡 Medium"
            observation = "Significant remaining work"
            next_action = ("Review remaining scope with " +
            owner + " and confirm the delivery plan."
            )
            outcome = "Updated work completion plan"
        else: 
            rank = 5
            level = "🟢 Normal"
            observation = "Pending work"
            next_action = ("Review progress with " +
                owner + " during Daily Scrum."
            )
            outcome = "Updated work item status"
        management_actions.append({

            "rank": rank,
            "level": level,
            "work_item": work_id,
            "owner": owner,
            "remaining_sp": remaining_sp,
            "observation": observation,
            "action": next_action,
            "outcome": outcome,
            "days_open": days_open

        })
        management_actions.sort(
        key=lambda x: (
            x["rank"],
            -x["days_open"],
            -x["remaining_sp"]
        )
    )

    return management_actions    

def developer_workload(items=None):
    
    if items is None:
        items = work_items
    
    current_items = get_current_sprint_items(items)
    #max_capacity = 10
    workload = {}

    for item in current_items:
        #if item["state"] != "Done":
            developer = item.get("assignedTo","Unassigned")
            state = item.get("state")
            #sp = item["storyPoints"]
            if developer not in workload:
                workload[developer] = {
                    "developer": developer,
                    "assignedSp":0,
                    "activeStories":0,
                    "newStories":0                    
                }
            remaining_sp = item.get(
                "remainingSP",
                item.get("storyPoints", 0)
            )
            if item["state"] == "Active":
                workload[developer]["assignedSp"] += remaining_sp
                workload[developer]["activeStories"] += 1

            elif item["state"] == "New":
                workload[developer]["assignedSp"] += remaining_sp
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

def next_sprint_capacity(
    working_days=10,
    daily_hours=9,
    meeting_hours=2.5,
    leave_days=None,
    planned_sp=None,
    sprint_data=None,
    items=None
):
    if sprint_data is None:
        sprint_data = Sprintdata
    if items is None:
        items = work_items
    
    leave_days = leave_days or {}
    planned_sp = planned_sp or {}

    historical_sprints = sprint_data["historical_sprints"]
    total_historical_sp = sum(
        sprint["completedSP"]
        for sprint in historical_sprints
    )
    total_historical_hours = sum(
        sprint["capacityHours"]
        for sprint in historical_sprints
    )
    if total_historical_hours > 0:
        sp_per_hour = (
            total_historical_sp / total_historical_hours
        )
    else:
        sp_per_hour = 0
    productive_hours = max(
        0,
        daily_hours - meeting_hours
    )
    developers = sorted({
        item["assignedTo"]
        for item in items
        if item.get("assignedTo")
    })
    capacity_data = []
    for developer in developers:
        leave = min(
            working_days,
            max(0, leave_days.get(developer, 0))
        )
        available_days = working_days - leave
        available_hours = (
                available_days * productive_hours
            )
        estimated_sp = (
                available_hours * sp_per_hour
            )
        allocated_sp = max(
                0,
                planned_sp.get(developer, 0)
            )
        estimated_effort_hours = (
                allocated_sp / sp_per_hour
        if sp_per_hour > 0
            else 0
        )
        if sp_per_hour == 0:
            status = "Insufficient Historical Data"
        elif allocated_sp > estimated_sp:
            status = "Overallocated"
        else:
            status = "Within Planning Capacity"
        capacity_data.append({

            "Developer": developer,
            "Working Days": available_days,
            "Available Hours": round(available_hours, 1),
            "Estimated SP Capacity": round(estimated_sp, 1),
            "Planned SP": allocated_sp,
            "Estimated Effort Hours": round(
                estimated_effort_hours, 1
            ),
            "Status": status

            })

    return capacity_data
def sprint_trend(sprint_data=None):
    if sprint_data is None:
        sprint_data = Sprintdata
    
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

def calculate_story_count(items=None):

    if items is None:
        items = work_items

    current_items = (get_current_sprint_items(items))    
    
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
            blocked_sp += story.get(
            "remainingSP",
            story["storyPoints"]
            )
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
    
def calculate_risk(completed_percentage, items=None,sprint_data=None):
#risk = ""
    if items is None:
        items = work_items
    if sprint_data is None:
        sprint_data = Sprintdata

    
    (
        total_storypoint,
        completed_sp,
        blocked_sp,
        active_sp,
        remaining_sp,
        completion_percentage
    ) = calculate_story_count()
    current_items = get_current_sprint_items(items)
    critical_bugs = 0

    for item in current_items:
        if (
            item["type"] == "Bug"
            and item["priority"] == "Critical"
            and item["state"] != "Done"
        ):
            critical_bugs += 1
        if blocked_sp >= 10:
            risk = "High"
        elif critical_bugs > 0:
            risk = "High"
        elif completed_percentage < 50:
            risk =  "High"
        elif blocked_sp >=5:
            risk = "Medium"
        elif completed_percentage < 75:
            risk = "Medium"
        else: 
            risk = "Low"
        
        return risk
    
#    return risk
def find_aging_story(items=None):
    if items is None:
        items = work_items
    current_items = get_current_sprint_items(items)
    aging_stories = []

    for story in current_items:
        state = story["state"]
        days_open = story["daysOpen"]

        #ignore completed user stories
        if state == "Done":
            continue

        is_aging = False

        #New Story
        if (state == "New" and days_open >= 3):
            is_aging = True
        #Active Story
        elif (state == "Active" and days_open >= 5):
            is_aging = True
        #Blocked story
        elif (state == "Blocked" and days_open >= 2):
            is_aging = True        

        if is_aging:
            aging_stories.append({
                "id": story["id"],
                "title": story["title"],
                "state": state,
                "daysOpen": days_open
            })

    return aging_stories

def recommendations(items=None):
    if items is None:
        items = work_items
    (
        total_storypoint,
        completed_sp,
        blocked_sp,
        active_sp,
        remaining_sp,
        completed_percentage

    ) = calculate_story_count(items)

    aging_story_details = find_aging_story()
    aging_count = len(find_aging_story())
    
    recs = []
    scope = scope_change_analysis()

    if scope["net_change"] > 0:

        recs.append(
        "An additional " + str(scope["added_sp"]) + " SP has increased the sprint scope by"        
        + str(scope["net_change"])
        + " SP ("
        + str(scope["scope_growth"])
        + "%). Review the impact on team capacity, confirm whether the new work supports the Sprint Goal, and agree on priorities with the Product Owner."        
    )

    if blocked_sp >= 10:

        recs.append("Critical blocked work detected. Immediate escalation required.")

    elif blocked_sp >= 5:

        recs.append("Blocked work detected. Review dependencies.")

    if aging_count > 0:
        recs.append("Focus on completing aging work items to reduce carryover risk.")

    if completed_percentage < 50:

        recs.append("Sprint completion is low. Consider scope reduction.")

    return {"recommendations":recs}   

def calculate_health_score(items=None,sprint_data=None):
    if items is None:
        items = work_items
    if sprint_data is None:
        sprint_data = Sprintdata

    (
        total_storypoint,
        completed_sp,
        blocked_sp,
        active_sp,
        remaining_sp,
        completed_percentage

    ) = calculate_story_count(items)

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

def sprint_prediction(items=None):
    
    (
        total_storypoint,
        completed_sp,
        blocked_sp,
        active_sp,
        remaining_sp,
        completed_percentage
    ) = calculate_story_count(items)
    
    trend = sprint_trend()
    avg_velocity = trend["avg_velocity"]
    
    #recent_sprints = historical_sprints[-3:]

    #velocities = [sprint["completedSP"]
        #for sprint in recent_sprints
    #]
    #if not velocities:
    #    return {
    #        "predicted_completion": None,
    #        "unfinished_sp": None,
    #        "predicted_sp": None,
    #        "forecast_status": "Insufficient Historical Data"
    #    }
    #average_velocity = sum(velocities) / len(velocities)
   
    if total_storypoint <= 0:
        return {
            "predicted_completion": None,
            "unfinished_sp": None,
            "historical_benchmark": None,
            "forecast_status": "No Sprint Data"
        }
    historical_benchmark = round(
        min(avg_velocity/total_storypoint * 100,100),1
    )
    actual_completion  = round(
        (completed_sp / total_storypoint) * 100,1
    )
    unfinished_sp = round(
        max(0, total_storypoint - completed_sp),
        1
    )

    if blocked_sp > 0:
        forecast_status = "Blocked Work Requires Attention"
    elif actual_completion < 50:
        forecast_status = "Low Current Completion"
    elif unfinished_sp > 0:
        forecast_status = "Sprint Closure Pending"
    else:
        forecast_status = "Sprint Completed"

    return {
        "predicted_completion": actual_completion,
        "unfinished_sp": unfinished_sp,
        "historical_benchmark": round(historical_benchmark, 1),
        "forecast_status": forecast_status
    }

def sprint_bug_summary(sprint_data=None, items=None):

    if sprint_data is None:
        sprint_data = Sprintdata

    if items is None:
        items = work_items

    sprint = sprint_data["current_sprint"]

    bugs_opened = sprint.get("bugsOpened", 0)
    bugs_closed = sprint.get("bugsClosed", 0)

    current_items = get_current_sprint_items(items)

    open_bug_items = [
        item
        for item in current_items
        if item.get("type", "").lower() == "bug"
        and item.get("state") != "Done"
    ]

    return {
        "bugs_opened": bugs_opened,
        "bugs_closed": bugs_closed,
        "net_bug_change": bugs_opened - bugs_closed,
        "open_bug_count": len(open_bug_items),
        "open_bug_ids": [
            item["id"] for item in open_bug_items
        ]
    }   
def historical_carryover_risk(items=None):

    if items is None:
        items = work_items

    historical_open = [
        item
        for item in items
        if item.get("sprint") != CURRENT_SPRINT
        and item.get("state") != "Done"
    ]

    critical_items = [
        item
        for item in historical_open
        if str(item.get("priority", "")).lower()
        == "critical"
    ]

    return {
        "open_count": len(historical_open),
        "critical_count": len(critical_items),
        "open_items": historical_open
    }

def sprint_delivery_assessment(
    completion_percentage,
    velocity_gap,
    bug_data,
    carryover
):

    concerns = []

    if completion_percentage < 50:
        concerns.append(
            "Low sprint completion"
        )

    if velocity_gap > 0:
        concerns.append(
            f"Velocity gap of {velocity_gap:.1f} SP"
        )

    if bug_data["open_bug_count"] > 0:
        concerns.append(
            f"{bug_data['open_bug_count']} "
            "unresolved current-sprint bug(s)"
        )

    if carryover["critical_count"] > 0:
        concerns.append(
            f"{carryover['critical_count']} "
            "critical historical item(s)"
        )

    if concerns:
        return (
            "Delivery attention required: "
            + "; ".join(concerns)
            + "."
        )

    return (
        "No delivery concerns identified by "
        "the configured checks."
    )

def scrum_master_email(items=None,sprint_data=None):
    if items is None:
        items = work_items
    if sprint_data is None:
        sprint_data = Sprintdata
    

    (
        total_storypoint,
        completed_sp,
        blocked_sp,
        active_sp,
        remaining_sp,
        completed_percentage

    ) = calculate_story_count(items)
    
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
    capacity_data = developer_workload(items)

    if capacity_data:

        resource_text = "\n".join(
            f"{member['developer']:<15} "
            f"{member['assignedSp']:<12} "
            f"{member['status']}"
            for member in capacity_data
        )
    else:
        resource_text = "No team resource data available."

    resource_table = (
        "TEAM RESOURCE AVAILABILITY\n"
        + "-" * 60 + "\n"
        + f"{'Developer':<15} {'Pending SP':<12} {'Status'}\n"
        + "-" * 60 + "\n"
        + resource_text
        )


    historical_items = get_historical_open_items()
    if historical_items:
        historical_text = "\n".join(
            item["id"]
            + " | "
            + item["sprint"]
            + " | "
            + item["state"]
            + " | "
            + str(item["daysOpen"])
            + " days open"
        for item in historical_items
        )
    else:
        historical_text = "No unresolved historical work."

    email_body = f"""

Sprint Health Assessment

The current sprint health score is {calculate_health_score(items)}/100.
Current sprint status
{summary_table}
{velocity_table}
{resource_table}

Aging Stories
{aging_text}

Unresolved Historical Work
{historical_text}

Recommended Actions
• {'\n• '.join(actions)}

Overall Assessment:
{assessment}

Regards,

Sprint Health Analyzer
"""
    return email_body

def executive_email(items=None, sprint_data=None):
    if items is None:
        items = work_items

    if sprint_data is None:
        sprint_data = Sprintdata
    
    
    (
        total_storypoint,
        completed_sp,
        blocked_sp,
        active_sp,
        remaining_sp,
        completed_percentage

    ) = calculate_story_count(items)

    risk = calculate_risk(completed_percentage)

    aging_story_ID = (find_aging_story())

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
    if (
        total_storypoint > 0
        and completed_sp == total_storypoint
        and remaining_sp == 0
        and blocked_sp == 0
        ):
        assessment = (
            "The sprint has achieved 100% completion,with all committed story points delivered.\n\n"
            "The sprint health score is " + str(calculate_health_score(items)) + "/100 and the overall delivery risk is " 
            + str(risk) + ".\n\n" "The sprint is successfully completed. "
            "Leadership can focus on reviewing delivery outcomes "
            "and preparing for the next sprint."
            )
        risks_text = "No outstanding delivery risks identified."

    leadership_actions = []

    if (
         total_storypoint > 0
         and completed_sp == total_storypoint
         and remaining_sp == 0
         and blocked_sp == 0
        ):
        recommendations_text = (
        "• Confirm acceptance of completed sprint deliverables.\n"
        "• Review sprint achievements with stakeholders.\n"
        "• Capture lessons learned during the retrospective.\n"
        "• Prepare priorities for the next sprint."
        )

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
EXECUTIVE OVERVIEW

Current Sprint Health Score: {calculate_health_score(items)}/100
Overall Risk Level: {risk}

SPRINT DELIVERY STATUS
{summary_table}

{velocity_table}

KEY RISKS
• {'\n• '.join(key_risks)}

LEADERSHIP RECOMMENDATIONS
• {'\n• '.join(leadership_actions)}

OVERALL ASSESSMENT

Sprint completion is currently {completed_percentage:.2f}%.
The sprint health score is {calculate_health_score(items)}/100 and the overall delivery risk is rated as {risk}.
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
{calculate_health_score(items)}/100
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
 

def sprint_context(sprint_data=None, items=None):
    if sprint_data is None:
        sprint_data = Sprintdata

    if items is None:
        items = work_items
    
    (
        total_storypoint,
        completed_sp,
        blocked_sp,
        active_sp,
        remaining_sp,
        completed_percentage

    ) = calculate_story_count(items)

    trend_data = sprint_trend()
    aging_story = find_aging_story()

    return {

        "health_score":calculate_health_score(items),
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
    
   