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
    sprint_prediction

)
from ai_service import (generate_recovery_plan)


st.set_page_config(
    page_title="Sprint Health Monitor",
    layout="wide"
)

st.markdown(
    """
    <h1 style='text-align: center; color:#4CAF50;'>
        🚀 Sprint Health Tracking & Assistant
    </h1>
    """,
    unsafe_allow_html=True
)

st.markdown(
    """
    <h4 style='text-align: center; color:gray;'>
        AI-Powered Sprint Risk Analysis & Forecasting
    </h4>
    """,
    unsafe_allow_html=True
)


trend_data = sprint_trend()
(
    total_storypoint,
    completed_sp,
    blocked_sp,
    active_sp,
    remaining_sp,
    completed_percentage

) = calculate_story_count()

risk = calculate_risk(completed_percentage)

# ======================================
# ROW 1 - SPRINT PERFORMANCE
# ======================================


st.subheader("📊 Sprint Performance")
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        label= "Sprint Health",
        value= f"{calculate_health_score()}/100",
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
        value=f"{trend_data['latest_velocity']} SP",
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

    st.metric(
        label="Sprint Forecast",
        value=trend_data["forecast_risk"],
        border=True
    )
# ======================================
# SPRINT HEALTH STATUS
# ======================================
score = calculate_health_score()

if score >= 80:
    st.success("✅ Healthy Sprint")
elif score >= 60:
    st.warning("⚠ Sprint Needs Attention")
else:
    st.error("🚨 Delivery Risk Detected")
st.divider()
# ======================================
# SPRINT PROGRESS
# ======================================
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


tab1,tab2, tab3, tab4, tab5 = st.tabs([
    "Dashboard",
    "Scrum Master",
    "Executive",
    "AI Assistant",
    "Generate Action Plan"
    ]
)
historical_df = pd.DataFrame(
    Sprintdata["historical_sprints"]
)

current_df = pd.DataFrame(
    [Sprintdata["current_sprint"]]
)

df = pd.concat(
    [historical_df, current_df],
    ignore_index=True
)

with tab1:

    st.subheader("Recommendations")
    actions = recommendations()["recommendations"]

    for action in actions:
        st.write(f"✅ {action}")

    left, center, right = st.columns([1, 3, 1])

    with center:
        st.subheader("Velocity Trend")

        st.bar_chart(
            df.set_index("sprint")["velocitySP"]
        )

with tab2:

    st.subheader("Scrum Master Summary")
    st.code(scrum_master_email())

with tab3:
    st.subheader("Executive Summary")
    st.code(executive_email())

with tab4:
    
    st.subheader("🔮 AI Sprint Prediction")
    prediction = sprint_prediction()
    
    if prediction["predicted_completion"] is not None:
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric(
                "Predicted Completion",
                f"{prediction['predicted_completion']}%",
                border = True
            )
        with col2:
            st.metric(
                "Expected Unfinished SP",
                prediction["unfinished_sp"],
                border = True
            )
        with col3:
            st.metric(
                "Forecast Status",
                prediction["forecast_status"],
                border = True
            )
            st.caption(
                "Forecast based on historical average velocity "
                "and current sprint completion."
            )
    else:
            st.info(prediction["forecast_status"])

    st.subheader("AI Sprint Recovery Assistant")
    status = st.empty()

    if st.button("Generate Recovery Plan"):

        #context = sprint_context()

        #st.json(context)

        with st.spinner("AI is analyzing sprint data..."):

            plan = generate_recovery_plan(sprint_context())

        st.success("Recovery plan generated")
        
        st.write(plan)
with tab5:
    st.subheader("🎯 Today's Action Items")

    actions = daily_action_items()

    for action in actions:

        st.markdown(f"• {action}")

st.markdown("---")

st.caption(
    "Sprint Health Assistant v1.0"
)

st.download_button(
    label="📧 Download Scrum Master Email",
    data=scrum_master_email(),
    file_name="Scrum_Master_Report.txt",
    mime="text/plain"
)
st.download_button(
    label="📧 Download Executive Summary",
    data=executive_email(),
    file_name="Executive_Summary.txt",
    mime="text/plain"
)
