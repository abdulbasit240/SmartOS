const $ = id => document.getElementById(id);


async function api(url, options) {

    const response = await fetch(url, options);
    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.error || "Request failed.");
    }

    return data;
}


function rows(target, items, keys) {

    target.replaceChildren();

    for (const item of items) {

        const tr = document.createElement("tr");

        for (const key of keys) {

            const td = document.createElement("td");

            td.textContent = item[key];
            tr.append(td);
        }

        target.append(tr);
    }
}


// Process Management

if (document.body.dataset.module === "processes") {

    async function refresh() {

        $("refresh-processes").disabled = true;

        try {

            const data = await api("/api/processes");

            rows(
                $("process-rows"),
                data,
                ["pid", "name", "status", "memory"]
            );

        } catch (error) {

            $("process-rows").replaceChildren();

            const tr = document.createElement("tr");
            const td = document.createElement("td");

            td.colSpan = 4;
            td.textContent = error.message;

            tr.append(td);
            $("process-rows").append(tr);

        } finally {

            $("refresh-processes").disabled = false;

        }
    }

    $("refresh-processes").onclick = refresh;

    $("run-demo").onclick = async () => {

        $("run-demo").disabled = true;

        $("demo-output").textContent =
            "Running child process...";

        try {

            const data = await api(
                "/api/process-demo",
                { method: "POST" }
            );

            $("demo-output").textContent =
                `Parent PID: ${data.parent_pid}\n` +
                `Child PID: ${data.child_pid}\n` +
                `${data.events.join("\n")}\n` +
                `Child alive after join: ${data.alive_after_join}`;

            refresh();

        } catch (error) {

            $("demo-output").textContent = error.message;

        } finally {

            $("run-demo").disabled = false;

        }
    };

    refresh();
}


// CPU Scheduling

if (document.body.dataset.module === "cpu") {

    $("scheduler-form").onsubmit = async event => {

        event.preventDefault();

        $("schedule-error").textContent = "";
        $("schedule-results").hidden = true;

        try {

            const processes = $("jobs").value
                .trim()
                .split(/\n/)
                .filter(line => line.trim())
                .map(line => {

                    const fields = line.split(",")
                        .map(value => value.trim());

                    if (
                        fields.length !== 4 ||
                        fields.slice(1).some(
                            value => !/^\d+$/.test(value)
                        )
                    ) {
                        throw new Error(
                            "Use PID, arrival, burst, priority."
                        );
                    }

                    return {
                        pid: fields[0],
                        arrival: Number(fields[1]),
                        burst: Number(fields[2]),
                        priority: Number(fields[3])
                    };

                });

            const data = await api("/api/cpu-schedule", {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    processes: processes,
                    algorithm: $("algorithm").value,
                    quantum: Number($("quantum").value)
                })

            });


            const metrics = $("schedule-metrics");

            metrics.replaceChildren();

            const values = [

                ["Average Waiting", data.avg_waiting],

                ["Average Turnaround", data.avg_turnaround],

                ["Average Response", data.avg_response],

                ["CPU Utilization", data.utilization + "%"]

            ];

            for (const [label, value] of values) {

                const card = document.createElement("article");

                card.className = "metric";

                const title = document.createElement("span");

                title.className = "metric-label";
                title.textContent = label;

                const number = document.createElement("h2");

                number.textContent = value;

                card.append(title, number);
                metrics.append(card);

            }


            const colors = [
                "#2563eb",
                "#047857",
                "#7c3aed",
                "#b45309",
                "#be185d",
                "#0e7490"
            ];

            const ids = data.processes.map(
                process => process.pid
            );

            $("gantt").replaceChildren();

            for (const segment of data.timeline) {

                const cell = document.createElement("div");

                cell.className = "gantt-cell";

                cell.style.flex =
                    `${segment.end - segment.start} 0 42px`;

                cell.style.background =
                    segment.pid === "Idle"
                    ? "#475569"
                    : colors[ids.indexOf(segment.pid) % colors.length];

                cell.textContent = segment.pid;

                cell.dataset.end = segment.end;

                cell.title =
                    `${segment.pid}: ${segment.start} to ${segment.end}`;

                const time = document.createElement("small");

                time.textContent = segment.start;

                cell.append(time);

                $("gantt").append(cell);

            }


            rows(
                $("schedule-rows"),
                data.processes,
                [
                    "pid",
                    "arrival",
                    "burst",
                    "priority",
                    "completion",
                    "turnaround",
                    "waiting",
                    "response"
                ]
            );

            $("schedule-results").hidden = false;

        } catch (error) {

            $("schedule-error").textContent = error.message;

        }
    };
}
