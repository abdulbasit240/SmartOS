const cpuHistory = [];
const maxPoints = 30;

function setText(id, value) {
    document.getElementById(id).textContent = value;
}

function setProgress(id, value) {
    document.getElementById(id).style.width =
        Math.max(0, Math.min(100, value)) + "%";
}

function updateChart(value) {
    cpuHistory.push(value);

    if (cpuHistory.length > maxPoints) {
        cpuHistory.shift();
    }

    const points = cpuHistory.map((value, index) => {
        const x = 40 + (index / (maxPoints - 1)) * 540;
        const y = 220 - (value / 100) * 200;

        return `${x},${y}`;
    });

    document.getElementById("chart-line")
        .setAttribute("points", points.join(" "));

    const lastX =
        40 + ((cpuHistory.length - 1) / (maxPoints - 1)) * 540;

    document.getElementById("chart-area")
        .setAttribute(
            "points",
            `40,220 ${points.join(" ")} ${lastX},220`
        );
}

async function loadSystemStats() {
    const connection = document.getElementById("connection");

    try {
        const response = await fetch("/api/system", {
            cache: "no-store"
        });

        if (!response.ok) {
            throw new Error("System API unavailable");
        }

        const data = await response.json();

        setText("cpu", data.cpu_usage.toFixed(1) + "%");
        setText("ram", data.ram_usage.toFixed(1) + "%");
        setText("disk", data.disk_usage.toFixed(1) + "%");
        setText("processes", data.processes);

        setProgress("cpu-bar", data.cpu_usage);
        setProgress("ram-bar", data.ram_usage);
        setProgress("disk-bar", data.disk_usage);

        setText("cores", data.cpu_cores + " logical processors");

        setText(
            "ram-details",
            `${data.ram_used} GB / ${data.ram_total} GB`
        );

        setText(
            "disk-details",
            `${data.disk_used} GB / ${data.disk_total} GB`
        );

        setText("system", data.system);
        setText("hostname", data.hostname);
        setText("logical-cores", data.cpu_cores);
        setText("total-memory", data.ram_total + " GB");
        setText("boot-time", data.boot_time);
        setText("updated", "Last updated: " + data.updated);

        connection.textContent = "System Online";
        connection.className = "live-status online";

        updateChart(data.cpu_usage);

    } catch (error) {
        connection.textContent = "Connection Lost";
        connection.className = "live-status offline";
        console.error(error);
    } finally {
        setTimeout(loadSystemStats, 2000);
    }
}

loadSystemStats();
