"""Core discrete-event simulation for a university cafeteria queue.

Model assumptions:
- Students arrive according to exponentially distributed inter-arrival times.
- Each student's service duration is uniformly distributed between configured bounds.
- There is one shared FCFS waiting queue.
- The first available counter serves the student at the front of the queue.
- All students are eventually served; no balking or reneging is modelled.
"""
from __future__ import annotations

import heapq
import random
from collections import deque
from typing import Any

import pandas as pd


def _generate_students(
    total_students: int,
    average_arrival_interval: float,
    min_service_time: float,
    max_service_time: float,
    seed: int,
) -> list[dict[str, float | int]]:
    """Generate a reproducible list of arrivals and service durations."""
    rng = random.Random(seed)
    students: list[dict[str, float | int]] = []
    arrival_time = 0.0

    for student_id in range(1, total_students + 1):
        arrival_time += rng.expovariate(1.0 / average_arrival_interval)
        service_time = rng.uniform(min_service_time, max_service_time)
        students.append({
            "student_id": student_id,
            "arrival_time": arrival_time,
            "service_time": service_time,
        })

    return students


def run_simulation(
    total_students: int = 100,
    number_of_counters: int = 2,
    average_arrival_interval: float = 2.0,
    min_service_time: float = 2.0,
    max_service_time: float = 5.0,
    seed: int = 42,
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    """Run an FCFS multi-counter discrete-event simulation.

    Returns:
        student_results: one row per student.
        counter_results: one row per service counter.
        metrics: overall performance measures.
    """
    if not isinstance(total_students, int) or total_students < 1:
        raise ValueError("Total students must be a positive integer.")
    if not isinstance(number_of_counters, int) or number_of_counters < 1:
        raise ValueError("Number of counters must be a positive integer.")
    if average_arrival_interval <= 0:
        raise ValueError("Average arrival interval must be greater than zero.")
    if min_service_time <= 0 or max_service_time < min_service_time:
        raise ValueError("Service-time limits are invalid.")

    students = _generate_students(
        total_students,
        average_arrival_interval,
        min_service_time,
        max_service_time,
        seed,
    )

    # Event tuple: (event_time, priority, sequence, event_type, payload).
    # A completion has priority 0, so a counter finishing at the same time
    # as a new arrival is considered available for that arrival.
    events: list[tuple[float, int, int, str, Any]] = []
    sequence = 0
    for student in students:
        heapq.heappush(
            events,
            (
                float(student["arrival_time"]),
                1,
                sequence,
                "arrival",
                student,
            ),
        )
        sequence += 1

    waiting_queue: deque[dict[str, float | int]] = deque()
    counter_busy: list[bool] = [False] * number_of_counters
    counter_busy_time: list[float] = [0.0] * number_of_counters
    counter_service_count: list[int] = [0] * number_of_counters
    results: dict[int, dict[str, Any]] = {}
    queue_samples: list[dict[str, float | int]] = []
    max_queue_length = 0

    def start_service(
        student: dict[str, float | int],
        counter_index: int,
        start_time: float,
    ) -> None:
        nonlocal sequence
        student_id = int(student["student_id"])
        service_time = float(student["service_time"])
        arrival_time = float(student["arrival_time"])
        completion_time = start_time + service_time

        counter_busy[counter_index] = True
        counter_busy_time[counter_index] += service_time
        counter_service_count[counter_index] += 1

        results[student_id] = {
            "Student ID": student_id,
            "Arrival Time (min)": arrival_time,
            "Counter": f"Counter {counter_index + 1}",
            "Service Start (min)": start_time,
            "Service Time (min)": service_time,
            "Waiting Time (min)": start_time - arrival_time,
            "Completion Time (min)": completion_time,
            "Time in System (min)": completion_time - arrival_time,
        }

        heapq.heappush(
            events,
            (
                completion_time,
                0,
                sequence,
                "completion",
                counter_index,
            ),
        )
        sequence += 1

    while events:
        event_time, _, _, event_type, payload = heapq.heappop(events)

        if event_type == "completion":
            counter_index = int(payload)
            counter_busy[counter_index] = False

            # Immediately serve the first student in the shared FCFS queue.
            if waiting_queue:
                next_student = waiting_queue.popleft()
                start_service(next_student, counter_index, event_time)

        elif event_type == "arrival":
            student = payload
            free_counters = [
                i for i, is_busy in enumerate(counter_busy) if not is_busy
            ]

            if free_counters:
                # Select the lowest-numbered available counter for consistency.
                start_service(student, free_counters[0], event_time)
            else:
                waiting_queue.append(student)
                max_queue_length = max(max_queue_length, len(waiting_queue))

            queue_samples.append({
                "Student ID": int(student["student_id"]),
                "Arrival Time (min)": float(student["arrival_time"]),
                "Queue Length": len(waiting_queue),
            })

    student_results = pd.DataFrame(
        [results[i] for i in sorted(results)]
    )
    total_completion_time = float(
        student_results["Completion Time (min)"].max()
    )
    total_service_time = float(student_results["Service Time (min)"].sum())

    counter_rows = []
    for i in range(number_of_counters):
        utilization = (
            counter_busy_time[i] / total_completion_time * 100
            if total_completion_time > 0 else 0.0
        )
        counter_rows.append({
            "Counter": f"Counter {i + 1}",
            "Students Served": counter_service_count[i],
            "Busy Time (min)": counter_busy_time[i],
            "Idle Time (min)": max(total_completion_time - counter_busy_time[i], 0.0),
            "Utilization (%)": utilization,
        })
    counter_results = pd.DataFrame(counter_rows)

    average_wait = float(student_results["Waiting Time (min)"].mean())
    metrics = {
        "total_students": total_students,
        "number_of_counters": number_of_counters,
        "students_served": int(len(student_results)),
        "average_waiting_time": average_wait,
        "maximum_waiting_time": float(student_results["Waiting Time (min)"].max()),
        "minimum_waiting_time": float(student_results["Waiting Time (min)"].min()),
        "average_service_time": float(student_results["Service Time (min)"].mean()),
        "average_time_in_system": float(student_results["Time in System (min)"].mean()),
        "maximum_queue_length": int(max_queue_length),
        "total_simulation_time": total_completion_time,
        "overall_counter_utilization": (
            total_service_time / (number_of_counters * total_completion_time) * 100
            if total_completion_time > 0 else 0.0
        ),
        "total_service_time": total_service_time,
    }

    return student_results, counter_results, metrics


def compare_scenarios(
    total_students: int = 100,
    counter_options: tuple[int, ...] = (1, 2, 3),
    average_arrival_interval: float = 2.0,
    min_service_time: float = 2.0,
    max_service_time: float = 5.0,
    seed: int = 42,
) -> pd.DataFrame:
    """Compare counter configurations using identical generated students."""
    rows = []
    for counter_count in counter_options:
        _, _, metrics = run_simulation(
            total_students=total_students,
            number_of_counters=counter_count,
            average_arrival_interval=average_arrival_interval,
            min_service_time=min_service_time,
            max_service_time=max_service_time,
            seed=seed,
        )
        rows.append({
            "Scenario": f"{counter_count} counter(s)",
            "Number of Counters": counter_count,
            "Students Served": metrics["students_served"],
            "Average Waiting Time (min)": metrics["average_waiting_time"],
            "Maximum Waiting Time (min)": metrics["maximum_waiting_time"],
            "Maximum Queue Length": metrics["maximum_queue_length"],
            "Total Simulation Time (min)": metrics["total_simulation_time"],
            "Overall Utilization (%)": metrics["overall_counter_utilization"],
        })
    return pd.DataFrame(rows)
