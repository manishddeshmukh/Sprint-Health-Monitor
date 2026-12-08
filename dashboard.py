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
    sprint_context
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

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Health Score",
        calculate_health_score()
    )

with col2:
    st.metric("Risk",risk)

with col3:
    st.metric("Velocity Trend",trend_data["velocityTrend"])

with col4:
    st.metric("Forecast",trend_data["forecast_risk"])

score = calculate_health_score()

if score >= 80:
    st.success("✅ Healthy Sprint")
elif score >= 60:
    st.warning("⚠ Sprint Needs Attention")
else:
    st.error("🚨 Delivery Risk Detected")

#with col2:
#    st.subheader("Health Score Trend")

#    st.line_chart(
#        df.set_index("sprint")["HealthScore"]
#        )

tab1,tab2, tab3, tab4 = st.tabs([
    "Dashboard",
    "Scrum Master",
    "Executive",
    "AI Assistant"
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
    st.subheader("AI Sprint Recovery Assistant")
    status = st.empty()

    if st.button("Generate Recovery Plan"):

        #context = sprint_context()

        #st.json(context)

        with st.spinner("AI is analyzing sprint data..."):

            plan = generate_recovery_plan(sprint_context())

        st.success("Recovery plan generated")
        
        st.write(plan)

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
