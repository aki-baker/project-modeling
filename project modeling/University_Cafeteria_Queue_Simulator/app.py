import io

import pandas as pd
import plotly.express as px
import streamlit as st

from simulation import run_simulation, compare_scenarios

st.set_page_config(
    page_title="University Cafeteria Queue Simulator",
    page_icon="🍽️",
    layout="wide",
)

st.title("🍽️ University Cafeteria Queue Simulator")
st.caption("Modeling & Simulation Semester Project | FCFS Discrete-Event Simulation")

st.markdown(
    """
    This application models students arriving at a university cafeteria,
    waiting in a shared queue, receiving service at available counters, and leaving.
    Change the simulation settings, run the model, inspect the statistics, and
    compare how different numbers of counters affect performance.
    """
)

with st.sidebar:
    st.header("Simulation Settings")
    total_students = st.slider("Number of students", 10, 500, 100, 10)
    number_of_counters = st.slider("Number of service counters", 1, 10, 2)
    arrival_interval = st.slider(
        "Average arrival interval (minutes)", 0.5, 10.0, 2.0, 0.5
    )
    min_service = st.slider(
        "Minimum service time (minutes)", 0.5, 10.0, 2.0, 0.5
    )
    max_service = st.slider(
        "Maximum service time (minutes)", 0.5, 15.0, 5.0, 0.5
    )
    seed = st.number_input(
        "Random seed (same seed = same student pattern)",
        min_value=0,
        max_value=999999,
        value=42,
        step=1,
    )
    run_clicked = st.button(
        "▶ Run Simulation",
        type="primary",
        use_container_width=True,
    )

    st.divider()
    st.caption("Model: shared FCFS queue; random student arrivals; random service times.")

if min_service > max_service:
    st.error("Minimum service time cannot be greater than maximum service time.")
    st.stop()

if "run_data" not in st.session_state:
    st.session_state.run_data = None

if run_clicked:
    with st.spinner("Running cafeteria simulation..."):
        students_df, counters_df, metrics = run_simulation(
            total_students=total_students,
            number_of_counters=number_of_counters,
            average_arrival_interval=arrival_interval,
            min_service_time=min_service,
            max_service_time=max_service,
            seed=int(seed),
        )
        comparison_df = compare_scenarios(
            total_students=total_students,
            counter_options=(1, 2, 3),
            average_arrival_interval=arrival_interval,
            min_service_time=min_service,
            max_service_time=max_service,
            seed=int(seed),
        )
        st.session_state.run_data = {
            "students": students_df,
            "counters": counters_df,
            "metrics": metrics,
            "comparison": comparison_df,
            "settings": {
                "total_students": total_students,
                "number_of_counters": number_of_counters,
                "arrival_interval": arrival_interval,
                "min_service": min_service,
                "max_service": max_service,
                "seed": int(seed),
            },
        }

data = st.session_state.run_data

if data is None:
    st.info("Choose your settings in the sidebar and click **Run Simulation** to begin.")
    st.subheader("How the simulation works")
    st.markdown(
        """
        1. Students arrive at random time intervals.
        2. If a counter is free, the student begins service.
        3. If all counters are busy, the student joins the FCFS waiting queue.
        4. When a counter becomes free, it serves the student who has waited longest.
        5. The application calculates waiting time, queue length, service time, and utilization.
        """
    )
    st.subheader("Experiments included")
    st.write("Compare 1, 2, and 3 service counters using the same generated student arrivals.")
    st.stop()

students_df = data["students"]
counters_df = data["counters"]
metrics = data["metrics"]
comparison_df = data["comparison"]

st.success(
    f'Simulation completed: {metrics["students_served"]} of '
    f'{metrics["total_students"]} students served.'
)

st.header("1. Performance Overview")
m1, m2, m3, m4 = st.columns(4)
m1.metric("Students served", f'{metrics["students_served"]:,}')
m2.metric("Average waiting time", f'{metrics["average_waiting_time"]:.2f} min')
m3.metric("Maximum queue length", f'{metrics["maximum_queue_length"]}')
m4.metric("Counter utilization", f'{metrics["overall_counter_utilization"]:.1f}%')

m5, m6, m7, m8 = st.columns(4)
m5.metric("Maximum waiting time", f'{metrics["maximum_waiting_time"]:.2f} min')
m6.metric("Average service time", f'{metrics["average_service_time"]:.2f} min')
m7.metric("Average time in system", f'{metrics["average_time_in_system"]:.2f} min')
m8.metric("Total simulation time", f'{metrics["total_simulation_time"]:.2f} min')

st.caption(
    f'Current run: {data["settings"]["total_students"]} students, '
    f'{data["settings"]["number_of_counters"]} counters, '
    f'seed {data["settings"]["seed"]}.'
)

st.divider()
st.header("2. Simulation Graphs")

left, right = st.columns(2)
with left:
    wait_fig = px.histogram(
        students_df,
        x="Waiting Time (min)",
        nbins=20,
        title="Distribution of Student Waiting Times",
        labels={"Waiting Time (min)": "Waiting time (minutes)"},
    )
    wait_fig.update_layout(yaxis_title="Number of students")
    st.plotly_chart(wait_fig, use_container_width=True)

with right:
    utilization_fig = px.bar(
        counters_df,
        x="Counter",
        y="Utilization (%)",
        title="Service Counter Utilization",
        text_auto=".1f",
    )
    utilization_fig.update_yaxes(range=[0, 100], title="Utilization (%)")
    st.plotly_chart(utilization_fig, use_container_width=True)

queue_fig = px.line(
    students_df,
    x="Student ID",
    y="Waiting Time (min)",
    title="Waiting Time for Each Student",
    markers=True,
    labels={"Student ID": "Student number", "Waiting Time (min)": "Waiting time (minutes)"},
)
st.plotly_chart(queue_fig, use_container_width=True)

st.divider()
st.header("3. Counter Performance")
st.dataframe(counters_df.round(2), use_container_width=True, hide_index=True)

st.divider()
st.header("4. Scenario Comparison")
st.write(
    "The comparison keeps the same student arrival and service-time random sequence "
    "while changing the number of counters. This makes the counter-count experiment fair."
)
st.dataframe(comparison_df.round(2), use_container_width=True, hide_index=True)

comparison_fig = px.bar(
    comparison_df,
    x="Scenario",
    y="Average Waiting Time (min)",
    color="Scenario",
    text_auto=".2f",
    title="How the Number of Counters Affects Average Waiting Time",
)
comparison_fig.update_layout(showlegend=False, yaxis_title="Average waiting time (minutes)")
st.plotly_chart(comparison_fig, use_container_width=True)

util_fig = px.bar(
    comparison_df,
    x="Scenario",
    y="Overall Utilization (%)",
    text_auto=".1f",
    title="Overall Counter Utilization by Scenario",
)
st.plotly_chart(util_fig, use_container_width=True)

st.divider()
st.header("5. Student-Level Simulation Results")
st.dataframe(students_df.round(2), use_container_width=True, hide_index=True)

csv_bytes = students_df.to_csv(index=False).encode("utf-8")
st.download_button(
    "⬇ Download student results (CSV)",
    data=csv_bytes,
    file_name="cafeteria_student_results.csv",
    mime="text/csv",
)

comparison_csv = comparison_df.to_csv(index=False).encode("utf-8")
st.download_button(
    "⬇ Download scenario comparison (CSV)",
    data=comparison_csv,
    file_name="cafeteria_scenario_comparison.csv",
    mime="text/csv",
)

st.divider()
st.header("6. Interpretation Guide")
best_row = comparison_df.loc[
    comparison_df["Average Waiting Time (min)"].idxmin()
]
st.write(
    f'In this run, **{best_row["Scenario"]}** produced the lowest average waiting '
    f'time ({best_row["Average Waiting Time (min)"]:.2f} minutes) among the '
    "three tested counter configurations."
)
st.info(
    "Interpret the results using your actual run. More counters usually reduce "
    "waiting, but each counter may be less busy. This simplified model does not "
    "include payment delays, menu selection, staff breaks, or students leaving the queue."
)

st.caption("University Cafeteria Queue Simulator | Python + Streamlit + Pandas + Plotly")
