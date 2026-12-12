import multiprocessing as mp

from flask import Flask, render_template, jsonify, request

from modules.system_monitor import get_system_stats

from modules.process_manager import (
    list_processes,
    process_demo
)

from modules.cpu_scheduler import schedule

from modules.lab_routes import lab


app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 128 * 1024

app.register_blueprint(lab)


@app.route("/")
def dashboard():

    return render_template("index.html")


@app.route("/api/system")
def system_stats():

    return jsonify(get_system_stats())


@app.route("/processes")
def processes_page():

    return render_template(
        "os_modules.html",
        module="processes",
        page_title="Process Management"
    )


@app.route("/cpu-scheduling")
def cpu_page():

    return render_template(
        "os_modules.html",
        module="cpu",
        page_title="CPU Scheduling"
    )


@app.route("/api/processes")
def processes_api():

    return jsonify(list_processes())


@app.route("/api/process-demo", methods=["POST"])
def process_demo_api():

    try:
        return jsonify(process_demo())

    except (RuntimeError, OSError) as error:
        return jsonify(error=str(error)), 500


@app.route("/api/cpu-schedule", methods=["POST"])
def cpu_schedule_api():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify(error="Invalid JSON input."), 400

    try:

        return jsonify(schedule(
            data.get("processes"),
            data.get("algorithm", "FCFS"),
            data.get("quantum", 2)
        ))

    except ValueError as error:

        return jsonify(error=str(error)), 400


if __name__ == "__main__":

    mp.freeze_support()

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
