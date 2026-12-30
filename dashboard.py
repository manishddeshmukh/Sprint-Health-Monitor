import streamlit as st
import pandas as pd
import smtplib 



from Sprint_service import (
    Sprintdata,
    sprint_trend,
    calculate_health_score,
    calculate_story_count,
    calculate_risk,
    recommendations,
    scrum_master_email,
    executive_email,
    sprint_context,
    daily_action_items,
    get_current_sprint_items,
    developer_workload,
    sprint_prediction,
    management_action_plan,
    scope_change_analysis,
    get_historical_open_items,
    historical_management_actions,
    next_sprint_capacity,
    SCENARIOS, load_scenario,
    sprint_bug_summary,
    historical_carryover_risk,
    sprint_delivery_assessment

    
)

from ai_service import (
    generate_recovery_plan,
    investigate_work_item
)
st.markdown("""
<style>
    /* Reduce spacing between Streamlit elements */
    div[data-testid="stVerticalBlock"] {
        gap: 0.5rem !important;
    }

    /* Reduce spacing around section headings */
    div[data-testid="stHeadingWithActionElements"] {
        margin-top: 0.1rem !important;
        margin-bottom: 0.1rem !important;
    }

    /* Reduce space around horizontal dividers */
    div[data-testid="stDivider"] {
        margin-top: 0.2rem !important;
        margin-bottom: 0.2rem !important;
    }

    /* Reduce spacing around alert messages */
    div[data-testid="stAlert"] {
        margin-top: 0.1rem !important;
        margin-bottom: 0.1rem !important;
    }
</style>
""", unsafe_allow_html=True)

st.set_page_config(
    page_title="Sprint Health Monitor",
    layout="wide"
)

st.markdown(
    """
    <h1 style='text-align: center; color:#4CAF50;'>
        🚀 SprintPulse AI
    </h1>
    """,
    unsafe_allow_html=True
)

st.markdown(
    """
    <h5 style='text-align: center; color:gray;'>
        AI-Powered Sprint Intelligence | Risk Detection | Recovery Planning
    </h5>
    """,
    unsafe_allow_html=True
)

selected_scenario = st.selectbox(
    "🧪 Select Sprint Scenario",
    options=list(SCENARIOS.keys()),
    index=0,
    key="selected_scenario"
)
st.caption(
    "ℹ️ This MVP uses synthetic test data for demonstration "
    "purposes, and I'd welcome your feedback and suggestions "
    "for improvement."
)
selected_sprint_data, selected_work_items = load_scenario(
    SCENARIOS[selected_scenario]
)
# ======================================
# BOLD NAVIGATION TABS
# ======================================


tab1, tab2, tab3, tab4, tab5,tab6,tab7  = st.tabs([
    "**Dashboard**",
    "**Scrum Master**",
    "**Executive Summary**",
    "**AI Assistant**",
    "**Action Center**",
    "**Next Sprint Planning**",
    "**💬 Feedback & Suggestions**"
])

trend = sprint_trend(
    sprint_data=selected_sprint_data
)
trend_data = sprint_trend()
(
    total_storypoint,
    completed_sp,
    blocked_sp,
    active_sp,
    remaining_sp,
    completed_percentage

) = calculate_story_count(selected_work_items)
health = calculate_health_score(
    items=selected_work_items,
    sprint_data=selected_sprint_data
)
risk = calculate_risk(
    completed_percentage,
    items=selected_work_items,
    sprint_data=selected_sprint_data
)
historical_df = pd.DataFrame(selected_sprint_data["historical_sprints"])
current_df = pd.DataFrame([selected_sprint_data["current_sprint"]])
df = pd.concat(
        [historical_df, current_df],
        ignore_index=True
    )

# Dashboard tab
st.markdown("""
<style>
    div[data-testid="stHeadingWithActionElements"] h3 {
        font-size: 20px !important;
        font-weight: 600 !important;
    }
</style>
""", unsafe_allow_html=True)
st.markdown("""
<style>
    /* Reduce metric value font size */
    div[data-testid="stMetricValue"] {
        font-size: 22px !important;
    }

    div[data-testid="stMetricValue"] > div {
        font-size: 22px !important;
    }

    div[data-testid="stMetricValue"] * {
        font-size: 22px !important;
    }

    /* Reduce metric label font size */
    div[data-testid="stMetricLabel"] {
        font-size: 14px !important;
    }

    div[data-testid="stMetricLabel"] * {
        font-size: 14px !important;
    }
</style>
""", unsafe_allow_html=True)
with tab1:

# ======================================
# ROW 1 - SPRINT PERFORMANCE
# ======================================

    st.subheader("📊 Sprint Performance")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label= "Sprint Health",
            value= f"{health}/100",
            border = True
        )

    with col2:
        st.metric(
            label="Sprint Completion",
            value=f"{completed_percentage:.1f}%",
            border=True
        )
    with col3:
         st.metric(
            label="Current Velocity",
            value=f"{completed_sp} SP",
            border=True
        )   
    with col4:
        st.metric(
            label="Sprint Risk",
            value=risk,
            border=True
        )
# ======================================
# ROW 2 - DELIVERY MONITORING
# ======================================
    st.subheader("🎯 Delivery Monitoring")
    col5, col6, col7, col8 = st.columns(4)

    with col5:
        st.metric(
            label="Completed Story Points",
            value=completed_sp,
            border=True
        )
    with col6:
        st.metric(
            label="Remaining Story Points",
            value=remaining_sp,
            border=True
        )
    with col7:
        st.metric(
            label="Blocked Story Points",
            value=blocked_sp,
            border=True
        )
    with col8:
        if risk == "High":
            forecast_status = "Intervention Needed"
        elif risk == "Medium":
            forecast_status = "At Risk"
        else:
            forecast_status = "On Track"
        st.metric(
            label="Sprint Forecast",
            value=forecast_status,
            border=True
        )
    #st.divider()
    # ======================================
    # SPRINT DELIVERY RISKS
    # ======================================
    st.subheader("⚠️ Sprint Delivery Risks")

    # Step 1: Calculate historical velocity benchmark
    historical_sprints = selected_sprint_data["historical_sprints"]
    historical_velocities = [
        sprint["velocitySP"]
        for sprint in historical_sprints
    ]    
    historical_average = (
        sum(historical_velocities) / len(historical_velocities)
        if historical_velocities else 0
    )
    # Step 2: Calculate velocity gap
    velocity_gap = max(
        0,
        historical_average - completed_sp
    )
    # Step 3: Get current-sprint bug information
    bug_data = sprint_bug_summary(
        selected_sprint_data,
        selected_work_items
    )
    # Step 4: Get historical carryover risks
    carryover = historical_carryover_risk(selected_work_items)

    # Step 5: Generate overall assessment   
    assessment = sprint_delivery_assessment(
        completed_percentage,
        velocity_gap,
        bug_data,
        carryover
    )   
    # Step 6: Display assessment
    st.warning(assessment)

    # Step 7: Display unresolved bugs
    if bug_data["open_bug_count"] > 0:
        st.warning(
            f"🐞 {bug_data['open_bug_count']} unresolved "
            f"current-sprint bug(s): "
            f"{', '.join(bug_data['open_bug_ids'])} "
            f"Sprint bug activity: "
            f"{bug_data['bugs_opened']} opened, "
            f"{bug_data['bugs_closed']} closed."
        )
    elif bug_data["net_bug_change"] > 0:
        st.warning(
            f"🐞 Sprint bug activity: "
            f"{bug_data['bugs_opened']} opened, "
            f"{bug_data['bugs_closed']} closed. "
            "Review the bug backlog for unresolved items."
        )
    
    # Step 8: Display historical carryover
    if carryover["open_count"] > 0:
        st.warning(
            f"📌 Historical Carryover Risk: "
            f"{carryover['open_count']} unresolved "
            f"item(s), including "
            f"{carryover['critical_count']} critical."
        )   
    st.divider()
# ======================================
# SPRINT HEALTH STATUS
# ======================================
    score = health

    if score >= 80:
        st.success("✅ Healthy Sprint")
    elif score >= 60:
        st.warning("⚠ Sprint Needs Attention")    
    st.subheader("📌 Sprint Scope Change")
    scope = scope_change_analysis(
    sprint_data=selected_sprint_data
    )
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(
            "Original Commitment",
            str(scope["original_scope"]) + " SP",
            border=True
        )
    with col2:
        st.metric(
            "Current Scope",
            str(scope["current_scope"]) + " SP",
            border=True
        )
    with col3:
        st.metric(
            "Net Scope Change",
            f"{scope['net_change']:+} SP",
            border=True
        )
    if scope["status"] == "Scope Increased":
        st.warning(
            "⚠️ Sprint scope increased by "
            + str(scope["scope_growth"])
            + "%. Review the impact on delivery commitments."
        )
    elif scope["status"] == "Scope Reduced":
        st.info(
            "Sprint scope reduced by "
            + str(abs(scope["net_change"]))
            + " SP."
        )
    if scope["net_change"] == 0:
        st.info(
        "ℹ️ No sprint scope changes detected. "
        "Scope stability does not indicate healthy delivery."
        )
    elif scope["net_change"] > 0:
        st.warning(
            f"⚠️ Sprint scope increased by "
            f"{scope['net_change']} SP. "
            "Review delivery impact"
        )
    else:
        st.info(
            f"ℹ️ Sprint scope reduced by "
            f"{abs(scope['net_change'])} SP."
        )    
# ======================================
# SPRINT PROGRESS
# ======================================
    with tab1:
        st.subheader("📈 Sprint Progress")
        progress_value = max(
            0.0,
        min(completed_percentage / 100, 1.0)
        )
    st.progress(progress_value)
    st.caption(
        f"{completed_sp} of {total_storypoint} "
        f"story points completed"
    )
    # ======================================
    # VELOCITY TREND
    # ======================================
    st.divider()
    st.subheader("📊 Velocity Trend")
    left, center, right = st.columns([1, 3, 1])

    with center:
        st.bar_chart(
            df.set_index("sprint")["velocitySP"]
        )

    #st.subheader("Recommendations")
    #actions = recommendations()["recommendations"]

    #for action in actions:
    #    st.write(f"✅ {action}")
with tab2:

    st.subheader("Scrum Master Summary")
    st.code(scrum_master_email(items=selected_work_items,sprint_data=selected_sprint_data))

with tab3:
    st.subheader("Executive Summary")
    st.code(executive_email(items=selected_work_items,sprint_data=selected_sprint_data))

with tab4:
    
    st.subheader("🔮 Sprint Delivery Assessment")
    prediction = sprint_prediction()

    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
        "Actual Completion",
                f"{prediction['predicted_completion']}%",
                border = True
            )
    with col2:
            st.metric(
                "Outstanding Story Points",
                prediction["unfinished_sp"],
                border = True
            )
    with col3:
            st.metric(
                "Historical Velocity Benchmark",
                prediction["historical_benchmark"],
                border = True
            )
    st.info(
        "Delivery Assessment:" + prediction["forecast_status"]
    )
    st.caption(
    "Historical benchmark is based on previous sprint velocity. "
    "It is not a prediction of final sprint completion."
    )

    st.subheader("AI Sprint Recovery Assistant")
    status = st.empty()

    if st.button("Generate Recovery Plan"):

        #context = sprint_context()
        #st.json(context)

        with st.spinner("AI is analyzing sprint data..."):

            plan = generate_recovery_plan(sprint_context(selected_sprint_data,selected_work_items))

        st.success("Recovery plan generated")        
        st.write(plan)

with tab5:
    st.subheader("🎯 Current Work items status")

    actions = daily_action_items(selected_work_items)

    if actions:
        df_actions = pd.DataFrame(actions)

        df_breakdown = df_actions[
            ["Work Item","Owner","Remaining SP","Observation"]
            ]
        st.dataframe(
            df_breakdown,
            hide_index=True,
            width = 650
        )
        total_remaining = df_breakdown["Remaining SP"].sum()
        st.caption(
            "Total outstanding work: "
            + str(total_remaining)
            + " SP across "
            + str(len(df_breakdown))
            + " Work Item."
        )
    else:
        st.success("No outstanding work items.")   

    st.subheader("⚠️ Unresolved Work from Previous Sprints")
    historical_items = get_historical_open_items(selected_work_items)
    if historical_items:
        historical_data = []
        for item in historical_items:
            historical_data.append({
                "Work Item": item["id"],
                "Original Sprint": item["sprint"],
                "Owner": item["assignedTo"],
                "State": item["state"],
                "Priority": item["priority"],
                "Days Open": item["daysOpen"],
                "Remaining SP": item.get("remainingSP",item["storyPoints"])
        })
        df_historical = pd.DataFrame(historical_data)
        st.dataframe(
            df_historical,
            hide_index=True,
            width=850
        )
        historical_sp = df_historical["Remaining SP"].sum()
        st.warning(
            "Unresolved historical work: "
            + str(historical_sp)
            + " SP. Confirm whether these items require "
            "attention or carryover into the current sprint."
        )

    else:
        st.success("No unresolved historical work identified.")

    st.subheader("🎯 Today's Management Action Plan")
    management_actions = management_action_plan(selected_work_items)
    top_actions = management_actions[:4]
    other_actions = management_actions[4:]
    historical_actions = historical_management_actions(selected_work_items)
    if management_actions:
        st.markdown("### Immediate Management Priorities")
    

    current_items = get_current_sprint_items(selected_work_items)
    items_by_id = {
        item["id"]: item
        for item in current_items
    
    }

    for action in top_actions:
        work_id = action["work_item"]
        with st.expander(
            action["level"] + " | "
            + work_id + " | "
            + action["owner"],
            expanded=True
        ):

            st.write("**Observation:** " + action["observation"])
            
            st.write("**Outstanding Work:** "+ str(action["remaining_sp"]) + " SP")
            st.write("**Management Action:** " + action["action"])
            st.write("**Expected Outcome:** " + action["outcome"])
            
            if st.button(
                "🤖 Investigate",
                key="investigate_" + work_id
            ):
                st.session_state["selected_investigation"] = work_id
            if st.session_state.get("selected_investigation") == work_id:
                developer_update = st.text_area(
                    "Enter the latest developer update",
                    key="update_" + work_id,
                    placeholder=(
                    "Example: Development is complete, "
                    "but integration testing is pending."
                    )
                )
                if st.button(
                        "Analyze Update",
                        key="analyze_" + work_id
                    ):
                    if not developer_update.strip():

                        st.warning(
                            "Please enter the developer update."
                        )
                    else:

                        selected_item = items_by_id.get(work_id)

                        if selected_item is None:

                            st.error("Work item not found.")
                        else:
                            with st.spinner(
                                "AI is investigating the work item..."
                            ):
                                try:
                                    analysis = investigate_work_item(
                                        selected_item,
                                        developer_update
                                    )
                                    st.session_state[
                                        "analysis_" + work_id
                                    ] = analysis
                                except Exception as e:

                                    st.error(
                                        "Investigation failed: " + str(e)
                                    )
        saved_analysis = st.session_state.get(
                "analysis_" + work_id
                )
    if saved_analysis:
        st.markdown("### AI Investigation Result")
        st.markdown(saved_analysis)

    if other_actions:

        st.markdown("### Additional Follow-ups")
        for action in other_actions:
            st.write(
                "• " + action["level"]
                + " | " + action["work_item"]
                + " | " + action["owner"]
                + " | " + action["observation"]
            )
    else:
        st.success("No outstanding management actions.")

with tab6:
    st.subheader("📅 Next Sprint Capacity Planning")
    st.write(
        "Plan developer capacity using working hours, "
        "leave, and historical sprint velocity."
    )
    col1, col2, col3 = st.columns(3)
    with col1:
        working_days = st.number_input(
            "Sprint Working Days",
            min_value=1,
            max_value=30,
            value=10
        )
    with col2:
        daily_hours = st.number_input(
            "Daily Working Hours",
            min_value=0.0,
            max_value=24.0,
            value=9.0,
            step=0.5
        )
    with col3:
        meeting_hours = st.number_input(
            "Meetings and Breaks (Hours/Day)",
            min_value=0.0,
            max_value=24.0,
            value=2.5,
            step=0.5
        )
    if meeting_hours >= daily_hours:

        st.error(
            "Meetings and breaks must be less "
            "than daily working hours."
        )
    else:

        productive_hours = daily_hours - meeting_hours

        st.metric(
            "Net Productive Hours Per Day",
            f"{productive_hours:.1f} hours"
        )
        base_capacity = next_sprint_capacity(
            working_days=working_days,
            daily_hours=daily_hours,
            meeting_hours=meeting_hours,
            sprint_data=selected_sprint_data,
            items=selected_work_items
        )
        st.subheader("👥 Developer Capacity Allocation")
        df_capacity = pd.DataFrame(base_capacity)
        df_capacity["Leave Days"] = 0
        df_capacity = df_capacity[
            [
                "Developer",
                "Leave Days",
                "Planned SP"
            ]
        ]
        edited_capacity = st.data_editor(
            df_capacity,
            hide_index=True,
            width="stretch",
            disabled=["Developer"],
            key="next_sprint_allocation"
        )
        leave_data = dict(
            zip(
                edited_capacity["Developer"],
                edited_capacity["Leave Days"]
            )
        )
        planned_data = dict(
            zip(
                edited_capacity["Developer"],
                edited_capacity["Planned SP"]
            )
        )
        capacity_result = next_sprint_capacity(
            working_days=working_days,
            daily_hours=daily_hours,
            meeting_hours=meeting_hours,
            leave_days=leave_data,
            planned_sp=planned_data,
            sprint_data=selected_sprint_data,
            items=selected_work_items
            )
        df_result = pd.DataFrame(capacity_result)
        st.subheader("📊 Capacity Validation")
        st.dataframe(
            df_result,
            hide_index=True,
            width="stretch"
        )
        total_hours = df_result["Available Hours"].sum()
        total_capacity_sp = df_result[
            "Estimated SP Capacity"
        ].sum()
        total_planned_sp = df_result["Planned SP"].sum()
        col4, col5, col6 = st.columns(3)
        with col4:
            st.metric(
                "Team Available Hours",
                f"{total_hours:.1f}"
            )
        with col5:
            st.metric(
                "Estimated Team SP Capacity",
                f"{total_capacity_sp:.1f}"
            )
        with col6:
            st.metric(
                "Planned Story Points",
                f"{total_planned_sp:.1f}"
            )
        EPSILON = 0.000001
        # Calculate from unrounded values where available.
        # Displayed capacities are currently rounded to 1 decimal.

        df_result["Capacity Gap"] = (
            df_result["Estimated SP Capacity"] - df_result["Planned SP"]
        )
        team_gap = (
            df_result["Estimated SP Capacity"].sum() - df_result["Planned SP"].sum()
        )
        overloaded = df_result[
            df_result["Capacity Gap"] < -EPSILON
        ].copy()
        available = df_result[
            df_result["Capacity Gap"] > EPSILON
        ].copy()
        if team_gap < -EPSILON:
            st.error(
                f"🔴 Team Overallocated: "
                f"Planned work exceeds estimated team capacity "
                f"by {abs(team_gap):.1f} SP."
            )
        # Identify the developer with the largest overload
        elif not overloaded.empty:
            overloaded_details = []
            total_excess_sp = 0.0
            for _, row in overloaded.iterrows():
                developer = row["Developer"]
                excess_sp = abs(float(row["Capacity Gap"]))
                total_excess_sp += excess_sp
                overloaded_details.append(
                    f"{developer} (+{excess_sp:.1f} SP)"
                )
            overloaded_text = ", ".join(overloaded_details)

            # Identify developers with available capacity
            available_developers = available.sort_values(
                "Capacity Gap",
                ascending=False
            )["Developer"].tolist()
            if available_developers:
                targets = ", ".join(available_developers)
                suggestion = (
                    f"💡 Consider redistributing approximately "
                    f"{total_excess_sp:.1f} SP of planned work "
                    f"from {overloaded_text} to developers "
                    f"with spare capacity ({targets}). "
                    f"Move complete stories or tasks where practical."
                )
            else:
                suggestion = (
                    "💡 No individual spare capacity available. "
                    "Review scope or sprint commitments."
                )
            st.warning(
                f"🟠 Individual Allocation Imbalance: "
                f"Team has {team_gap:.1f} SP of estimated "
                f"remaining capacity, but "
                f"{len(overloaded)} developer(s) exceed "
                f"their individual planning limits.\n\n"
                f"{suggestion}"
            )           
with tab7:

    st.subheader("💬 Feedback & Suggestions")

    st.write(
        "Thank you for exploring SprintPulse AI! "
        "Your feedback will help improve this MVP."
    )

    feedback_url = (
        "https://forms.cloud.microsoft/r/GU7fmVA0Tk?embed=true"
    )
    st.iframe(
        feedback_url,
        width="stretch",
        height=750,
        alt="SprintPulse AI Feedback Form"
    )
st.markdown("---")
st.caption(
    "Sprint Health Assistant v1.0"
)

# st.download_button(
#     label="📧 Download Scrum Master Email",
#     data=scrum_master_email(),
#     file_name="Scrum_Master_Report.txt",
#     mime="text/plain"
# )
# st.download_button(
#     label="📧 Download Executive Summary",
#     data=executive_email(),
#     file_name="Executive_Summary.txt",
#     mime="text/plain"
# )
