const container = document.getElementById("cards-container");

async function fetchFieldData(field, results = 50) {
  const res = await fetch(`/api/field/${field}?results=${results}`);
  return res.json();
}

async function createDashboard() {
  container.innerHTML = "";

  for (const [field, title] of Object.entries(fieldMap)) {
    const card = document.createElement("div");
    card.className = "card";
    card.onclick = () => (window.location.href = `/details/${field}`);

    const heading = document.createElement("h3");
    heading.textContent = title;

    const valueDiv = document.createElement("div");
    valueDiv.className = "value";
    valueDiv.id = `val${field}`;
    valueDiv.textContent = "--";

    const chartBox = document.createElement("div");
    chartBox.className = "chart-box";
    const canvas = document.createElement("canvas");
    canvas.id = `chart${field}`;
    canvas.style.width = "100%";
    canvas.style.height = "160px";
    chartBox.appendChild(canvas);

    card.appendChild(heading);
    card.appendChild(valueDiv);
    card.appendChild(chartBox);
    container.appendChild(card);

    // Load chart data
    const data = await fetchFieldData(field, 50);
    const labels = data.labels || [];
    const values = data.values || [];

    new Chart(canvas, {
      type: "line",
      data: {
        labels: labels,
        datasets: [
          {
            label: title,
            data: values,
            borderColor: "rgba(0, 123, 255, 0.8)",
            borderWidth: 2,
            fill: false,
            tension: 0.3,
          },
        ],
      },
      options: {
        responsive: true,
        scales: {
          x: { display: false },
          y: { beginAtZero: true },
        },
      },
    });

    // Set latest value
    if (latest && latest[`field${field}`]) {
      valueDiv.textContent = latest[`field${field}`];
    }
  }
}

// Refresh every 30s
createDashboard();
setInterval(createDashboard, 30000);
