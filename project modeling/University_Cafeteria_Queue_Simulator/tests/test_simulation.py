import unittest

from simulation import run_simulation, compare_scenarios


class CafeteriaSimulationTests(unittest.TestCase):
    def test_all_students_are_served(self):
        students, counters, metrics = run_simulation(total_students=30, number_of_counters=2)
        self.assertEqual(len(students), 30)
        self.assertEqual(metrics["students_served"], 30)
        self.assertEqual(int(counters["Students Served"].sum()), 30)

    def test_waiting_times_are_non_negative(self):
        students, _, _ = run_simulation(total_students=50, number_of_counters=1)
        self.assertTrue((students["Waiting Time (min)"] >= 0).all())

    def test_one_counter_fcfs_has_no_parallel_service(self):
        students, _, _ = run_simulation(total_students=20, number_of_counters=1)
        ordered = students.sort_values("Student ID")
        previous_completion = 0.0
        for _, student in ordered.iterrows():
            self.assertGreaterEqual(
                student["Service Start (min)"] + 1e-9,
                student["Arrival Time (min)"]
            )
            self.assertGreaterEqual(
                student["Service Start (min)"] + 1e-9,
                previous_completion
            )
            previous_completion = student["Completion Time (min)"]

    def test_same_seed_is_reproducible(self):
        first, _, first_metrics = run_simulation(seed=123)
        second, _, second_metrics = run_simulation(seed=123)
        self.assertTrue(first.equals(second))
        self.assertEqual(first_metrics, second_metrics)

    def test_scenario_comparison_returns_three_scenarios(self):
        comparison = compare_scenarios(total_students=40)
        self.assertEqual(len(comparison), 3)
        self.assertEqual(
            comparison["Number of Counters"].tolist(),
            [1, 2, 3]
        )

    def test_invalid_settings_raise_error(self):
        with self.assertRaises(ValueError):
            run_simulation(total_students=0)
        with self.assertRaises(ValueError):
            run_simulation(number_of_counters=0)
        with self.assertRaises(ValueError):
            run_simulation(min_service_time=5, max_service_time=2)


if __name__ == "__main__":
    unittest.main()
