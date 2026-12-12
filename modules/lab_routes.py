from flask import Blueprint, render_template, request, jsonify

from modules import lab_engine as engine


lab = Blueprint("lab", __name__)


def field(name, label, value="", options=None, kind="text"):

    return {
        "name": name,
        "label": label,
        "value": value,
        "options": options or [],
        "kind": kind
    }


LABS = {

    "thread-management": {
        "title": "Thread Management",
        "description": "Create and execute actual concurrent threads.",
        "fields": [
            field("count", "Number of Threads", "4")
        ],
        "run": engine.threads
    },

    "ipc": {
        "title": "Interprocess Communication",
        "description": "Exchange messages between actual parent and child processes.",
        "fields": [
            field(
                "message",
                "Message to Child Process",
                "Hello from SmartOS"
            )
        ],
        "run": engine.ipc
    },

    "memory-management": {
        "title": "Memory Management",
        "description": "Simulate dynamic memory allocation using free memory holes.",
        "fields": [
            field(
                "blocks",
                "Memory Block Sizes",
                "100 500 200 300 600"
            ),
            field(
                "jobs",
                "Process Memory Requirements",
                "212 417 112 426"
            ),
            field(
                "algorithm",
                "Allocation Algorithm",
                "First Fit",
                [
                    "First Fit",
                    "Next Fit",
                    "Best Fit",
                    "Worst Fit"
                ]
            )
        ],
        "run": engine.memory
    },

    "page-replacement": {
        "title": "Page Replacement",
        "description": "Analyse page faults, page hits and virtual memory frames.",
        "fields": [
            field(
                "references",
                "Page Reference String",
                "7 0 1 2 0 3 0 4 2 3 0 3 2"
            ),
            field("frames", "Number of Frames", "3"),
            field(
                "algorithm",
                "Replacement Algorithm",
                "FIFO",
                ["FIFO", "LRU", "Optimal", "LFU"]
            )
        ],
        "run": engine.paging
    },

    "deadlock-management": {
        "title": "Deadlock Management",
        "description": (
            "Analyse resource safety using Banker's safety algorithm. "
            "For detection mode, enter outstanding requests instead "
            "of maximum claims."
        ),
        "fields": [
            field(
                "mode",
                "Analysis Mode",
                "Banker safety",
                ["Banker safety", "Detection"]
            ),
            field(
                "available",
                "Available Resources",
                "3 3 2"
            ),
            field(
                "allocation",
                "Allocation Matrix",
                "0 1 0\n2 0 0\n3 0 2\n2 1 1\n0 0 2",
                kind="textarea"
            ),
            field(
                "claims",
                "Maximum Claim / Request Matrix",
                "7 5 3\n3 2 2\n9 0 2\n2 2 2\n4 3 3",
                kind="textarea"
            )
        ],
        "run": engine.deadlock
    },

    "deadlock-prevention": {
        "title": "Deadlock Prevention",
        "description": (
            "Use actual locks and a fixed resource acquisition "
            "order to prevent circular waiting."
        ),
        "fields": [],
        "run": engine.prevention
    },

    "synchronization": {
        "title": "Process Synchronization",
        "description": (
            "Demonstrate the Producer-Consumer Problem "
            "using actual threads, locks and semaphores."
        ),
        "fields": [
            field("capacity", "Buffer Capacity", "3"),
            field("count", "Number of Items", "8")
        ],
        "run": engine.synchronization
    },

    "disk-scheduling": {
        "title": "Disk Scheduling",
        "description": (
            "Calculate simulated disk head movement. "
            "SCAN and C-SCAN include boundary movement when required."
        ),
        "fields": [
            field(
                "requests",
                "Disk Requests",
                "98 183 37 122 14 124 65 67"
            ),
            field("head", "Initial Head Position", "53"),
            field("maximum", "Maximum Cylinder", "199"),
            field(
                "direction",
                "Head Direction",
                "Up",
                ["Up", "Down"]
            ),
            field(
                "algorithm",
                "Scheduling Algorithm",
                "FCFS",
                ["FCFS", "SSTF", "SCAN", "C-SCAN"]
            )
        ],
        "run": engine.disk
    },

    "file-management": {
        "title": "File Management",
        "description": (
            "Create, read and append actual files inside "
            "the SmartOS storage folder."
        ),
        "fields": [
            field(
                "operation",
                "File Operation",
                "List",
                [
                    "List",
                    "Create directory",
                    "Create file",
                    "Read file",
                    "Append text"
                ]
            ),
            field(
                "path",
                "Relative File or Directory Path",
                ""
            ),
            field(
                "content",
                "File Content",
                "SmartOS file management demonstration.",
                kind="textarea"
            )
        ],
        "run": engine.files
    }
}


@lab.get("/lab/<name>")
def lab_page(name):

    if name not in LABS:
        return "Module not found.", 404

    config = LABS[name]

    return render_template(
        "lab.html",
        config=config,
        module_name=name
    )


@lab.post("/api/lab/<name>")
def lab_api(name):

    if name not in LABS:
        return jsonify(error="Module not found."), 404

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify(error="Invalid input."), 400

    config = LABS[name]

    for item in config["fields"]:

        value = data.get(item["name"])

        if not isinstance(value, str) or len(value) > 10000:
            return jsonify(error="Invalid field value."), 400

    try:

        return jsonify(config["run"](data))

    except (ValueError, OSError, RuntimeError, EOFError) as error:

        return jsonify(error=str(error)), 400
