import unittest
import tempfile

from modules.cpu_scheduler import schedule
from modules.process_manager import process_demo
from modules import lab_engine as engine
from modules.lab_routes import LABS

from app import app


class SmartOSTests(unittest.TestCase):

    def setUp(self):

        self.jobs = [

            dict(
                pid="P1",
                arrival=0,
                burst=5,
                priority=2
            ),

            dict(
                pid="P2",
                arrival=1,
                burst=3,
                priority=1
            ),

            dict(
                pid="P3",
                arrival=2,
                burst=8,
                priority=3
            ),

            dict(
                pid="P4",
                arrival=3,
                burst=2,
                priority=1
            )
        ]


    def test_01_process_management(self):

        output = process_demo()

        self.assertNotEqual(
            output["parent_pid"],
            output["child_pid"]
        )

        self.assertEqual(output["exit_code"], 0)

        self.assertFalse(output["alive_after_join"])


    def test_02_cpu_scheduling(self):

        algorithms = [

            "FCFS",
            "SJF",
            "SRTF",
            "Priority",
            "Round Robin"
        ]

        for algorithm in algorithms:

            with self.subTest(algorithm=algorithm):

                output = schedule(
                    self.jobs,
                    algorithm,
                    2
                )

                self.assertEqual(
                    output["total_time"], 18
                )

                self.assertEqual(
                    output["utilization"], 100
                )

                for process in output["processes"]:

                    self.assertGreaterEqual(
                        process["waiting"], 0
                    )

        fcfs = schedule(self.jobs, "FCFS")

        self.assertEqual(
            fcfs["avg_waiting"], 5.75
        )

        self.assertEqual(
            fcfs["avg_turnaround"], 10.25
        )


    def test_03_thread_management(self):

        output = engine.threads({
            "count": "4"
        })

        self.assertEqual(
            output["summary"]["Completed"], 4
        )

        self.assertEqual(
            len(output["tables"][0]["rows"]), 8
        )


    def test_04_ipc(self):

        output = engine.ipc({
            "message": "hello smartos"
        })

        self.assertEqual(
            output["summary"]["Exit code"], 0
        )

        self.assertNotEqual(
            output["summary"]["Parent PID"],
            output["summary"]["Child PID"]
        )

        self.assertEqual(
            output["tables"][0]["rows"][1][2],
            "HELLO SMARTOS"
        )


    def test_05_memory_management(self):

        expected = {
            "First Fit": 741,
            "Next Fit": 741,
            "Best Fit": 1167,
            "Worst Fit": 741
        }

        for algorithm, allocated in expected.items():

            with self.subTest(algorithm=algorithm):

                output = engine.memory({

                    "blocks": "100 500 200 300 600",

                    "jobs": "212 417 112 426",

                    "algorithm": algorithm
                })

                self.assertEqual(
                    output["summary"]["Allocated units"],
                    allocated
                )


    def test_06_page_replacement(self):

        expected = {
            "FIFO": 10,
            "LRU": 9,
            "Optimal": 7,
            "LFU": 8
        }

        for algorithm, faults in expected.items():

            with self.subTest(algorithm=algorithm):

                output = engine.paging({

                    "references": "7 0 1 2 0 3 0 4 2 3 0 3 2",

                    "frames": "3",

                    "algorithm": algorithm
                })

                self.assertEqual(
                    output["summary"]["Page faults"],
                    faults
                )


    def test_07_deadlock_safety(self):

        output = engine.deadlock({

            "mode": "Banker safety",

            "available": "3 3 2",

            "allocation": "0 1 0\n2 0 0\n3 0 2\n2 1 1\n0 0 2",

            "claims": "7 5 3\n3 2 2\n9 0 2\n2 2 2\n4 3 3"
        })

        self.assertEqual(
            output["summary"]["Status"],
            "Safe state"
        )


    def test_08_deadlock_detection(self):

        output = engine.deadlock({

            "mode": "Detection",

            "available": "0 0",

            "allocation": "1 0\n0 1",

            "claims": "0 1\n1 0"
        })

        self.assertEqual(
            output["summary"]["Status"],
            "Deadlock detected"
        )


    def test_09_deadlock_prevention(self):

        output = engine.prevention({})

        self.assertEqual(
            output["summary"]["Completed"], 2
        )


    def test_10_synchronization(self):

        output = engine.synchronization({

            "capacity": "3",

            "count": "8"
        })

        self.assertEqual(
            output["summary"]["Produced"], 8
        )

        self.assertEqual(
            output["summary"]["Consumed"], 8
        )

        self.assertEqual(
            output["summary"]["Final buffer size"], 0
        )

        for row in output["tables"][0]["rows"]:

            self.assertGreaterEqual(row[2], 0)

            self.assertLessEqual(row[2], 3)


    def test_11_disk_scheduling(self):

        expected = {

            "FCFS": 640,

            "SSTF": 236,

            "SCAN": 331,

            "C-SCAN": 382
        }

        for algorithm, movement in expected.items():

            with self.subTest(algorithm=algorithm):

                output = engine.disk({

                    "maximum": "199",

                    "head": "53",

                    "requests": "98 183 37 122 14 124 65 67",

                    "direction": "Up",

                    "algorithm": algorithm
                })

                self.assertEqual(
                    output["summary"]["Total head movement"],
                    movement
                )


    def test_12_file_management(self):

        with tempfile.TemporaryDirectory() as folder:

            engine.files({

                "operation": "Create directory",

                "path": "documents",

                "content": ""

            }, folder)

            engine.files({

                "operation": "Create file",

                "path": "documents/demo.txt",

                "content": "SmartOS"

            }, folder)

            engine.files({

                "operation": "Append text",

                "path": "documents/demo.txt",

                "content": " Test"

            }, folder)

            output = engine.files({

                "operation": "Read file",

                "path": "documents/demo.txt"

            }, folder)

            self.assertEqual(
                output["tables"][0]["rows"][0][0],
                "SmartOS Test"
            )

            with self.assertRaises(ValueError):

                engine.files({

                    "operation": "Read file",

                    "path": "../outside.txt"

                }, folder)


    def test_13_frontend_routes(self):

        client = app.test_client()

        paths = [
            "/",
            "/processes",
            "/cpu-scheduling"
        ]

        paths.extend(
            f"/lab/{name}" for name in LABS
        )

        for path in paths:

            with self.subTest(path=path):

                response = client.get(path)

                self.assertEqual(
                    response.status_code, 200
                )


    def test_14_api_integration(self):

        client = app.test_client()

        for name, config in LABS.items():

            with self.subTest(module=name):

                data = {
                    field["name"]: field["value"]
                    for field in config["fields"]
                }

                response = client.post(

                    f"/api/lab/{name}",

                    json=data
                )

                self.assertEqual(
                    response.status_code, 200
                )

                self.assertIn(
                    "summary",
                    response.get_json()
                )


if __name__ == "__main__":

    unittest.main()
