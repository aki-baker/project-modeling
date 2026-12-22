# University Cafeteria Queue Simulator

A beginner-friendly Python semester project for the Modeling and Simulation course.

## Project summary

This project simulates students arriving at a university cafeteria, joining a shared
First-Come, First-Served (FCFS) queue when all counters are busy, receiving service,
and leaving. The interactive Streamlit dashboard displays performance statistics,
charts, counter utilization, student-level results, and scenario comparisons.

## Features

- Random student arrivals (exponential inter-arrival times)
- Random food service durations (uniform distribution)
- Shared FCFS waiting queue
- Multiple service counters
- Average, minimum, and maximum waiting times
- Average time in the cafeteria
- Maximum queue length
- Counter busy time and utilization
- Interactive Plotly charts
- Student-level results table
- CSV downloads
- Comparison of 1, 2, and 3 service counters
- Reproducible runs using a random seed

## Project structure

```text
University_Cafeteria_Queue_Simulator/
├── app.py
├── simulation.py
├── requirements.txt
├── README.md
├── PROJECT_REPORT_OUTLINE.md
├── PRESENTATION_GUIDE.md
└── tests/
    └── test_simulation.py
```

## Requirements

- Python 3.10 or newer
- Internet connection for installing packages
- VS Code or another Python editor (recommended)

## Run on Windows

1. Extract the ZIP archive.
2. Open the extracted folder in VS Code.
3. Open the VS Code terminal.
4. Create and activate a virtual environment (recommended):

   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

5. Install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

6. Run the dashboard:

   ```bash
   python -m streamlit run app.py
   ```

7. Streamlit will display a local address, usually `http://localhost:8501`.
   Open it in your browser if it does not open automatically.

## Run on macOS or Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Simulation model

### Arrival process

Student inter-arrival times are generated using an exponential distribution:

`I ~ Exponential(mean = average arrival interval)`

The arrival time of student i is the previous arrival time plus the new inter-arrival interval.

### Service process

Each student's service duration is generated uniformly between the minimum and maximum service-time settings:

`T ~ Uniform(minimum service time, maximum service time)`

### Queue discipline

A single shared FCFS queue is used. If a student arrives and a counter is free,
the student starts service immediately. If all counters are busy, the student joins
the end of the queue. When a counter finishes, it takes the student at the front
of the queue.

### Performance formulas

- Waiting time = Service start time − Arrival time
- Completion time = Service start time + Service duration
- Time in system = Completion time − Arrival time
- Average waiting time = Sum of all student waiting times / Number of students
- Counter utilization = Counter busy time / Total simulation time × 100
- Overall utilization = Total service time / (Number of counters × Total simulation time) × 100

## Experiments

The dashboard compares:
- Scenario A: 1 service counter
- Scenario B: 2 service counters
- Scenario C: 3 service counters

The same random seed is used for each scenario so that the generated student arrivals
and service durations are comparable. The number of counters is the main changed factor.

## Model assumptions and limitations

- Students do not leave the queue before being served.
- All students are served.
- Counters have the same service-time distribution.
- There is one shared FCFS waiting queue.
- Student arrival intervals are independent random values.
- Service durations are independent random values.
- Payment delays, menu choice, staff breaks, food shortages, and priority service are not modelled.

These assumptions should be stated during the project demonstration and in the report.

## Testing

Run the included tests from the project folder:

```bash
python -m unittest discover -s tests -v
```

## Suggested division of work for two students

**Student 1 — Simulation developer**
- Explain and maintain `simulation.py`.
- Understand the arrival and service distributions.
- Verify FCFS queue behaviour and formulas.
- Run and validate test cases.

**Student 2 — Dashboard developer**
- Explain and maintain `app.py`.
- Manage Streamlit inputs, charts, tables, and downloads.
- Test the interface and prepare the demonstration.

**Both students**
- Interpret scenario results.
- Write the report and prepare slides.
- Rehearse the final demonstration.

## Final submission checklist

- [ ] Complete Python source code (`app.py`, `simulation.py`)
- [ ] Working interactive Streamlit dashboard
- [ ] Actual simulation results, graphs, and statistics
- [ ] Comparison of at least two scenarios
- [ ] Working demonstration
- [ ] Project report and presentation, if requested by instructor
