import multiprocessing as mp
import threading
import time
import os

from pathlib import Path
from collections import deque, Counter


def numbers(text, minimum=0, maximum=10000, limit=100):
    values = [int(x) for x in text.replace(",", " ").split()]

    if not 1 <= len(values) <= limit:
        raise ValueError("Invalid number of values.")

    if any(not minimum <= v <= maximum for v in values):
        raise ValueError("Values out of range.")

    return values


def integer(text, minimum, maximum):
    value = int(text)

    if not minimum <= value <= maximum:
        raise ValueError(
            f"Enter a value from {minimum} to {maximum}."
        )

    return value


def result(summary, *tables):
    return {
        "summary": summary,
        "tables": [
            {
                "title": title,
                "columns": columns,
                "rows": rows
            }
            for title, columns, rows in tables
        ]
    }


# THREAD MANAGEMENT

def threads(data):

    count = integer(data["count"], 2, 10)

    events = []
    lock = threading.Lock()
    barrier = threading.Barrier(count)

    start = time.perf_counter()

    def worker(i):

        with lock:
            events.append([
                i,
                threading.get_native_id(),
                "Started",
                round(time.perf_counter() - start, 3)
            ])

        barrier.wait()
        time.sleep(0.1)

        with lock:
            events.append([
                i,
                threading.get_native_id(),
                "Finished",
                round(time.perf_counter() - start, 3)
            ])

    workers = [
        threading.Thread(target=worker, args=(i + 1,))
        for i in range(count)
    ]

    for w in workers:
        w.start()

    for w in workers:
        w.join()

    return result(
        {
            "Type": "Actual threads",
            "Parent PID": os.getpid(),
            "Completed": count
        },
        (
            "Thread Lifecycle",
            ["Worker", "Native Thread ID", "Event", "Seconds"],
            events
        )
    )


# INTERPROCESS COMMUNICATION

def pipe_worker(conn):

    try:
        message = conn.recv()

        conn.send({
            "pid": os.getpid(),
            "reply": message.upper()
        })

    finally:
        conn.close()


def ipc(data):

    message = data["message"].strip()

    if not 1 <= len(message) <= 200:
        raise ValueError("Enter 1 to 200 characters.")

    ctx = mp.get_context("spawn")

    parent, child = ctx.Pipe()

    process = ctx.Process(
        target=pipe_worker,
        args=(child,)
    )

    process.start()
    child.close()

    try:

        parent.send(message)

        if not parent.poll(8):
            raise RuntimeError("Child reply timed out.")

        reply = parent.recv()

        process.join(5)

        if process.is_alive() or process.exitcode != 0:
            raise RuntimeError(
                "Child did not finish successfully."
            )

        return result(
            {
                "Type": "Actual multiprocessing pipe",
                "Parent PID": os.getpid(),
                "Child PID": reply["pid"],
                "Exit code": process.exitcode
            },
            (
                "Pipe Messages",
                ["From", "To", "Message"],
                [
                    ["Parent", "Child", message],
                    ["Child", "Parent", reply["reply"]]
                ]
            )
        )

    finally:

        parent.close()

        if process.is_alive():
            process.terminate()
            process.join()

        process.close()


# MEMORY MANAGEMENT

def memory(data):

    holes = numbers(data["blocks"], 1)
    jobs = numbers(data["jobs"], 1)

    algorithm = data["algorithm"]

    if algorithm not in (
        "First Fit", "Next Fit", "Best Fit", "Worst Fit"
    ):
        raise ValueError("Unknown algorithm.")

    initial = sum(holes)
    pointer = 0

    rows = []

    for i, size in enumerate(jobs, 1):

        order = list(range(len(holes)))

        if algorithm == "Next Fit":
            order = order[pointer:] + order[:pointer]

        candidates = [
            j for j in order
            if holes[j] >= size
        ]

        if not candidates:

            rows.append([
                f"P{i}",
                size,
                "Not allocated",
                "-",
                sum(holes)
            ])

            continue

        if algorithm == "Best Fit":

            j = min(
                candidates,
                key=lambda k: holes[k]
            )

        elif algorithm == "Worst Fit":

            j = max(
                candidates,
                key=lambda k: holes[k]
            )

        else:
            j = candidates[0]

        holes[j] -= size
        pointer = j

        rows.append([
            f"P{i}",
            size,
            f"B{j + 1}",
            holes[j],
            sum(holes)
        ])

    return result(
        {
            "Algorithm": algorithm,
            "Allocated units": initial - sum(holes),
            "Free units": sum(holes),
            "Largest free hole": max(holes)
        },
        (
            "Allocation Steps",
            [
                "Process",
                "Size",
                "Block",
                "Block Remaining",
                "Total Free"
            ],
            rows
        ),
        (
            "Final Free Holes",
            ["Block", "Free Units"],
            [
                [i + 1, v]
                for i, v in enumerate(holes)
            ]
        )
    )


# PAGE REPLACEMENT

def paging(data):

    refs = numbers(data["references"])

    capacity = integer(data["frames"], 1, 10)

    algorithm = data["algorithm"]

    if algorithm not in ("FIFO", "LRU", "Optimal", "LFU"):
        raise ValueError("Unknown algorithm.")

    frames = []

    inserted = {}
    last = {}

    frequency = Counter()

    faults = 0
    rows = []

    for i, page in enumerate(refs):

        hit = page in frames

        if not hit:

            faults += 1

            if len(frames) == capacity:

                if algorithm == "FIFO":
                    victim = min(frames, key=inserted.get)

                elif algorithm == "LRU":
                    victim = min(frames, key=last.get)

                elif algorithm == "LFU":

                    victim = min(
                        frames,
                        key=lambda p: (
                            frequency[p],
                            inserted[p]
                        )
                    )

                else:

                    future = refs[i + 1:]

                    victim = max(
                        frames,
                        key=lambda p:
                        future.index(p)
                        if p in future
                        else float("inf")
                    )

                frames[frames.index(victim)] = page

                frequency.pop(victim, None)

            else:
                frames.append(page)

            inserted[page] = i

        last[page] = i

        frequency[page] += 1

        rows.append([
            i + 1,
            page,
            *frames,
            *(["-"] * (capacity - len(frames))),
            "Hit" if hit else "Fault"
        ])

    return result(
        {
            "Algorithm": algorithm,
            "Page faults": faults,
            "Page hits": len(refs) - faults,
            "Hit rate": (
                f"{100 * (len(refs) - faults) / len(refs):.1f}%"
            )
        },
        (
            "Frame History",
            [
                "Step",
                "Page",
                *[
                    f"Frame {i + 1}"
                    for i in range(capacity)
                ],
                "Result"
            ],
            rows
        )
    )


# DEADLOCK MANAGEMENT

def matrix(text):

    rows = [
        numbers(line, limit=10)
        for line in text.splitlines()
        if line.strip()
    ]

    if not 1 <= len(rows) <= 20:
        raise ValueError("Enter 1 to 20 matrix rows.")

    return rows


def deadlock(data):

    available = numbers(data["available"], limit=10)

    allocation = matrix(data["allocation"])

    claims = matrix(data["claims"])

    mode = data["mode"]

    if mode not in ("Banker safety", "Detection"):
        raise ValueError("Unknown mode.")

    if (
        len(claims) != len(allocation)
        or any(
            len(r) != len(available)
            for r in allocation + claims
        )
    ):
        raise ValueError("Matrix dimensions must match.")

    if mode == "Banker safety":

        need = [
            [m - a for m, a in zip(mrow, arow)]
            for mrow, arow in zip(claims, allocation)
        ]

        if any(v < 0 for row in need for v in row):

            raise ValueError(
                "Maximum claim cannot be smaller than allocation."
            )

    else:
        need = claims

    work = available.copy()

    remaining = [
        i for i, r in enumerate(allocation)
        if mode == "Banker safety" or any(r)
    ]

    sequence = []
    steps = []

    while remaining:

        i = next(
            (
                i for i in remaining
                if all(
                    n <= w
                    for n, w in zip(need[i], work)
                )
            ),
            None
        )

        if i is None:
            break

        before = work.copy()

        work = [
            w + a
            for w, a in zip(work, allocation[i])
        ]

        remaining.remove(i)

        sequence.append(f"P{i}")

        steps.append([
            f"P{i}",
            str(before),
            str(need[i]),
            str(work)
        ])

    if mode == "Banker safety":

        status = (
            "Unsafe state" if remaining else "Safe state"
        )

    else:

        status = (
            "Deadlock detected"
            if remaining
            else "No deadlock detected"
        )

    unfinished_label = (
        "Unfinished resource holders"
        if mode == "Detection"
        else "Unfinished processes"
    )

    return result(
        {
            "Mode": mode,
            "Status": status,
            "Completion sequence": " → ".join(sequence) or "None",
            unfinished_label: ", ".join(
                f"P{i}" for i in remaining
            ) or "None"
        },
        (
            "Resource Analysis",
            ["Process", "Allocation", "Need / Request"],
            [
                [f"P{i}", str(a), str(n)]
                for i, (a, n) in enumerate(
                    zip(allocation, need)
                )
            ]
        ),
        (
            "Resource Release Steps",
            [
                "Process",
                "Work Before",
                "Need / Request",
                "Work After"
            ],
            steps
        )
    )


# DEADLOCK PREVENTION

def prevention(data):

    locks = [
        threading.Lock(),
        threading.Lock()
    ]

    events = []

    def worker(i):

        with locks[0]:

            events.append([
                i, "Acquired resource A"
            ])

            with locks[1]:

                events.append([
                    i, "Acquired resource B"
                ])

            events.append([
                i, "Released B, then releasing A"
            ])

    workers = [
        threading.Thread(target=worker, args=(i,))
        for i in (1, 2)
    ]

    for w in workers:
        w.start()

    for w in workers:
        w.join()

    return result(
        {
            "Type": "Actual threads and locks",
            "Strategy": "Fixed resource ordering",
            "Completed": 2
        },
        (
            "Resource Events",
            ["Thread", "Event"],
            events
        )
    )


# PROCESS SYNCHRONIZATION

def synchronization(data):

    capacity = integer(data["capacity"], 1, 10)

    count = integer(data["count"], 1, 30)

    buffer = deque()

    events = []
    consumed = []

    empty = threading.Semaphore(capacity)
    full = threading.Semaphore(0)

    lock = threading.Lock()

    def producer():

        for item in range(1, count + 1):

            empty.acquire()

            with lock:

                buffer.append(item)

                events.append([
                    "Producer",
                    item,
                    len(buffer)
                ])

            full.release()

    def consumer():

        for _ in range(count):

            full.acquire()

            with lock:

                item = buffer.popleft()

                consumed.append(item)

                events.append([
                    "Consumer",
                    item,
                    len(buffer)
                ])

            empty.release()

    workers = [
        threading.Thread(target=producer),
        threading.Thread(target=consumer)
    ]

    for w in workers:
        w.start()

    for w in workers:
        w.join()

    return result(
        {
            "Type": "Actual threads, lock and semaphores",
            "Produced": count,
            "Consumed": len(consumed),
            "Final buffer size": len(buffer)
        },
        (
            "Producer-Consumer Events",
            ["Thread", "Item", "Buffer Size"],
            events
        )
    )


# DISK SCHEDULING

def disk(data):

    maximum = integer(data["maximum"], 1, 10000)

    head = integer(data["head"], 0, maximum)

    requests = numbers(
        data["requests"], 0, maximum
    )

    algorithm = data["algorithm"]
    direction = data["direction"]

    if (
        algorithm not in ("FCFS", "SSTF", "SCAN", "C-SCAN")
        or direction not in ("Up", "Down")
    ):
        raise ValueError("Invalid algorithm or direction.")

    order = []

    if algorithm == "FCFS":

        order = [
            (v, "Request") for v in requests
        ]

    elif algorithm == "SSTF":

        pending = requests.copy()

        current = head

        while pending:

            current = min(
                pending,
                key=lambda v: (
                    abs(v - current), v
                )
            )

            pending.remove(current)

            order.append((current, "Request"))

    else:

        flip = lambda v: (
            maximum - v if direction == "Down" else v
        )

        h = flip(head)

        values = sorted(map(flip, requests))

        upper = [v for v in values if v >= h]
        lower = [v for v in values if v < h]

        order = [
            (flip(v), "Request")
            for v in upper
        ]

        if lower:

            order.append((
                flip(maximum), "Boundary"
            ))

            if algorithm == "C-SCAN":

                order.append((flip(0), "Wrap"))

                order.extend(
                    (flip(v), "Request")
                    for v in lower
                )

            else:

                order.extend(
                    (flip(v), "Request")
                    for v in reversed(lower)
                )

    current = head
    total = 0
    rows = []

    for target, kind in order:

        movement = abs(target - current)

        total += movement

        rows.append([
            current,
            target,
            kind,
            movement,
            total
        ])

        current = target

    return result(
        {
            "Algorithm": algorithm,
            "Requests served": len(requests),
            "Total head movement": total
        },
        (
            "Head Movement (Cylinders)",
            ["From", "To", "Type", "Movement", "Cumulative"],
            rows
        )
    )


# FILE MANAGEMENT

def files(data, root=None):

    root = Path(
        root or
        Path(__file__).resolve().parents[1]
        / "data" / "virtual_files"
    ).resolve()

    root.mkdir(parents=True, exist_ok=True)

    operation = data["operation"]

    name = data["path"].strip()

    if (
        len(name) > 160
        or any(c in name for c in '\\:*?"<>|')
        or any(
            p in ("..", ".") or p.endswith((" ", "."))
            for p in name.split("/") if p
        )
        or name.startswith("/")
    ):
        raise ValueError(
            "Use a relative path such as notes/demo.txt."
        )

    path = (root / name).resolve()

    if not path.is_relative_to(root):
        raise ValueError("Path outside SmartOS storage.")

    content = data.get("content", "")

    if len(content) > 10000:
        raise ValueError("Text is too long.")

    if operation == "List":

        entries = sorted(
            path.iterdir(),
            key=lambda p: p.name
        )[:100]

        return result(
            {
                "Operation": "Directory listing",
                "Path": name or "/"
            },
            (
                "Files and Folders",
                ["Name", "Type"],
                [
                    [
                        p.name,
                        "Directory" if p.is_dir() else "File"
                    ]
                    for p in entries
                ]
            )
        )

    if path == root:
        raise ValueError("Enter a file or folder name.")

    if operation == "Create directory":

        path.mkdir(
            parents=True,
            exist_ok=True
        )

    elif operation == "Create file":

        with path.open("x", encoding="utf-8") as f:
            f.write(content)

    elif operation == "Append text":

        if not path.is_file():
            raise ValueError("Create the file first.")

        with path.open("a", encoding="utf-8") as f:
            f.write(content)

    elif operation == "Read file":

        with path.open("r", encoding="utf-8") as f:

            return result(
                {
                    "Operation": operation,
                    "Path": name
                },
                (
                    "File Content",
                    ["Text"],
                    [[f.read(10000)]]
                )
            )

    else:
        raise ValueError("Unknown operation.")

    return result({
        "Operation": operation,
        "Path": name,
        "Status": "Success"
    })
