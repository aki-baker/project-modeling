# Project Report — University Cafeteria Queue Simulator

> Complete the highlighted placeholders after running your own simulation. Do not present expected values as measured results.

## 1. Introduction
Describe the problem of long student queues during university lunch breaks and why service-counter capacity matters.

## 2. Problem Statement
A university cafeteria has a limited number of service counters. Students arrive at different times and require different service durations. When all counters are busy, students wait. The project simulates this process and measures its performance.

## 3. Objectives
1. Generate random student arrivals.
2. Simulate food service at multiple counters.
3. Manage a shared First-Come, First-Served queue.
4. Calculate student waiting times and counter utilization.
5. Compare cafeteria performance under different counter counts.

## 4. System Scope and Assumptions
- Student inter-arrival times follow an exponential distribution.
- Service times follow a uniform distribution between selected limits.
- One shared FCFS queue is used.
- All students are served.
- Counters have identical service characteristics.
- The model excludes payment delays, food shortages, staff breaks, and customers leaving the queue.

## 5. Methodology
Explain the event-driven simulation:
1. Generate student arrival and service-time data.
2. Add arrival events to the event list.
3. Process arrivals and service completions in chronological order.
4. Place students in the shared queue when all counters are occupied.
5. On service completion, assign the free counter to the next waiting student.
6. Record each student's arrival, service start, service duration, waiting time, and completion time.

## 6. Mathematical Model
- Waiting time = Service start − Arrival time
- Completion time = Service start + Service time
- Time in system = Completion time − Arrival time
- Average waiting time = Total waiting time / Total students
- Counter utilization = Counter busy time / Total simulation time × 100

## 7. Tools and Technologies
- Python — simulation logic
- Streamlit — interactive dashboard
- Pandas — tabular data and calculations
- Plotly — charts and visualization

## 8. Experiments and Results

Use the dashboard to compare at least two scenarios. Recommended experiment:

| Scenario | Students | Counters |
|---|---:|---:|
| A | 100 | 1 |
| B | 100 | 2 |
| C | 100 | 3 |

Keep the arrival interval, service-time limits, and random seed the same.

Fill in your actual output:

| Measure | 1 counter | 2 counters | 3 counters |
|---|---:|---:|---:|
| Average waiting time (min) | [result] | [result] | [result] |
| Maximum waiting time (min) | [result] | [result] | [result] |
| Maximum queue length | [result] | [result] | [result] |
| Overall utilization (%) | [result] | [result] | [result] |

Insert screenshots or exported charts from the dashboard.

## 9. Discussion
Explain how adding counters affected waiting time, queue length, and utilization. Discuss any surprising result and relate it to the model assumptions.

## 10. Conclusion
Summarize what the simulation showed about cafeteria service capacity. State which tested configuration gave the lowest average waiting time and discuss the trade-off in counter utilization.

## 11. Limitations and Future Improvements
Possible future improvements include different service types, lunch-time arrival peaks, staff breaks, limited menu availability, customers abandoning queues, and a more detailed animation.

## 12. References
List course notes, the supplied Modeling and Simulation Project Guide, and any external references actually used.
