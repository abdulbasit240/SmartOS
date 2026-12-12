from collections import deque


ALGORITHMS = (
    "FCFS",
    "SJF",
    "SRTF",
    "Priority",
    "Round Robin"
)


def schedule(processes, algorithm="FCFS", quantum=2):

    if algorithm not in ALGORITHMS:
        raise ValueError("Unknown scheduling algorithm.")

    if not isinstance(processes, list) or not 1 <= len(processes) <= 30:
        raise ValueError("Enter 1 to 30 processes.")

    if type(quantum) is not int or not 1 <= quantum <= 100:
        raise ValueError("Quantum must be an integer from 1 to 100.")

    jobs = []
    names = set()

    for i, p in enumerate(processes):

        if not isinstance(p, dict):
            raise ValueError("Invalid process.")

        name = p.get("pid")
        a = p.get("arrival")
        b = p.get("burst")
        pr = p.get("priority", 1)

        if (
            not isinstance(name, str)
            or not name.strip()
            or len(name) > 20
            or name == "Idle"
            or name in names
        ):
            raise ValueError("Enter unique process IDs, excluding Idle.")

        if (
            any(type(v) is not int for v in (a, b, pr))
            or not (0 <= a <= 1000)
            or not (1 <= b <= 100)
            or not (0 <= pr <= 100)
        ):
            raise ValueError("Invalid arrival, burst or priority.")

        names.add(name)

        jobs.append({
            "pid": name,
            "arrival": a,
            "burst": b,
            "priority": pr,
            "order": i,
            "remaining": b,
            "first": None,
            "completion": None
        })

    pending = deque(sorted(
        jobs,
        key=lambda p: (p["arrival"], p["order"])
    ))

    ready = []
    current = None
    t = 0
    elapsed = 0
    timeline = []

    def segment(pid, start, end):

        if (
            timeline
            and timeline[-1]["pid"] == pid
            and timeline[-1]["end"] == start
        ):
            timeline[-1]["end"] = end

        else:
            timeline.append({
                "pid": pid,
                "start": start,
                "end": end
            })

    while pending or ready or current is not None:

        while pending and pending[0]["arrival"] <= t:
            ready.append(pending.popleft())

        if (
            algorithm == "Round Robin"
            and current is not None
            and elapsed == quantum
        ):
            ready.append(current)
            current = None

        if (
            algorithm == "SRTF"
            and current is not None
            and ready
        ):
            candidate = min(
                ready,
                key=lambda p: (
                    p["remaining"],
                    p["arrival"],
                    p["order"]
                )
            )

            if candidate["remaining"] < current["remaining"]:
                ready.append(current)
                current = None

        if current is None:

            if not ready:
                next_t = pending[0]["arrival"]
                segment("Idle", t, next_t)
                t = next_t
                continue

            if algorithm == "SJF":
                current = min(
                    ready,
                    key=lambda p: (
                        p["burst"],
                        p["arrival"],
                        p["order"]
                    )
                )

            elif algorithm == "SRTF":
                current = min(
                    ready,
                    key=lambda p: (
                        p["remaining"],
                        p["arrival"],
                        p["order"]
                    )
                )

            elif algorithm == "Priority":
                current = min(
                    ready,
                    key=lambda p: (
                        p["priority"],
                        p["arrival"],
                        p["order"]
                    )
                )

            else:
                current = ready[0]

            ready.remove(current)
            elapsed = 0

        if current["first"] is None:
            current["first"] = t

        segment(current["pid"], t, t + 1)

        current["remaining"] -= 1
        elapsed += 1
        t += 1

        if current["remaining"] == 0:
            current["completion"] = t
            current = None

    rows = []

    for p in jobs:

        tat = p["completion"] - p["arrival"]

        rows.append({
            "pid": p["pid"],
            "arrival": p["arrival"],
            "burst": p["burst"],
            "priority": p["priority"],
            "completion": p["completion"],
            "turnaround": tat,
            "waiting": tat - p["burst"],
            "response": p["first"] - p["arrival"]
        })

    return {
        "algorithm": algorithm,
        "timeline": timeline,
        "processes": rows,

        "avg_waiting": round(
            sum(p["waiting"] for p in rows) / len(rows), 2
        ),

        "avg_turnaround": round(
            sum(p["turnaround"] for p in rows) / len(rows), 2
        ),

        "avg_response": round(
            sum(p["response"] for p in rows) / len(rows), 2
        ),

        "utilization": round(
            100 * sum(p["burst"] for p in rows) / t, 2
        ),

        "total_time": t
    }
