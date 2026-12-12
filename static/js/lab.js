const form = document.getElementById("lab-form");

const executeButton =
    document.getElementById("execute-button");

const errorBox =
    document.getElementById("lab-error");

const results =
    document.getElementById("lab-results");

const summary =
    document.getElementById("lab-summary");

const tables =
    document.getElementById("lab-tables");


function element(tag, text, className) {

    const node = document.createElement(tag);

    if (text !== undefined) {
        node.textContent = text;
    }

    if (className) {
        node.className = className;
    }

    return node;
}


function renderSummary(data) {

    summary.replaceChildren();

    for (const [key, value] of Object.entries(data)) {

        const card = element("article", undefined, "metric");

        const label = element(
            "span",
            key,
            "metric-label"
        );

        const number = element("h2", value);

        card.append(label, number);

        summary.append(card);
    }
}


function renderTables(data) {

    tables.replaceChildren();

    for (const item of data) {

        const panel = element(
            "section",
            undefined,
            "panel module-panel"
        );

        const heading = element(
            "div",
            undefined,
            "panel-heading"
        );

        heading.append(
            element("h3", item.title)
        );

        const wrapper = element(
            "div",
            undefined,
            "table-scroll"
        );

        const table = element("table");

        const thead = element("thead");

        const headerRow = element("tr");

        for (const name of item.columns) {

            headerRow.append(
                element("th", name)
            );

        }

        thead.append(headerRow);

        const tbody = element("tbody");

        for (const row of item.rows) {

            const tr = element("tr");

            for (const value of row) {

                const td = element("td", value);

                if (value === "Hit") {
                    td.classList.add("result-hit");
                }

                if (
                    value === "Fault" ||
                    value === "Not allocated"
                ) {
                    td.classList.add("result-fault");
                }

                if (item.title.toLowerCase() === "file content") {
                    td.classList.add("file-text");
                }

                tr.append(td);

            }

            tbody.append(tr);

        }

        if (item.rows.length === 0) {

            const tr = element("tr");

            const td = element("td", "No records");

            td.colSpan = item.columns.length;

            tr.append(td);

            tbody.append(tr);
        }

        table.append(thead, tbody);

        wrapper.append(table);

        panel.append(heading, wrapper);

        tables.append(panel);
    }
}


form.addEventListener("submit", async event => {

    event.preventDefault();

    errorBox.textContent = "";

    results.hidden = true;

    executeButton.disabled = true;

    executeButton.textContent = "Executing...";

    const data = Object.fromEntries(
        new FormData(form).entries()
    );

    try {

        const moduleName = document.body.dataset.lab;

        const response = await fetch(
            `/api/lab/${moduleName}`,
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify(data)
            }
        );

        const output = await response.json();

        if (!response.ok) {

            throw new Error(
                output.error || "Execution failed."
            );

        }

        renderSummary(output.summary);

        renderTables(output.tables);

        document.getElementById(
            "execution-time"
        ).textContent =
            "Executed at " + new Date().toLocaleTimeString();

        results.hidden = false;

    } catch (error) {

        errorBox.textContent = error.message;

    } finally {

        executeButton.disabled = false;

        executeButton.textContent = "Execute Module";

    }
});


form.addEventListener("reset", () => {

    errorBox.textContent = "";

    results.hidden = true;

});
