/**
 * Renders a Lighthouse-style speedometer gauge using a Chart.js doughnut
 * chart. Chart.js has no built-in "gauge" type, so this is the standard
 * technique: one colored segment for the score, one transparent segment
 * for the remainder, rotated to form a half-circle arc.
 */
function getScoreColor(score) {
    // Thresholds match Google's own Lighthouse scoring convention,
    // so colors feel familiar to anyone who's used PageSpeed Insights.
    if (score >= 90) return "#198754"; // Bootstrap success green
    if (score >= 50) return "#ffc107"; // Bootstrap warning yellow
    return "#dc3545"; // Bootstrap danger red
}

function renderGauge(canvasId, score) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;

    const color = getScoreColor(score);

    new Chart(ctx, {
        type: "doughnut",
        data: {
            datasets: [{
                data: [score, 100 - score],
                backgroundColor: [color, "#e9ecef"],
                borderWidth: 0,
            }],
        },
        options: {
            circumference: 270,
            rotation: 225,
            cutout: "75%",
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                tooltip: { enabled: false },
                legend: { display: false },
            },
        },
        plugins: [{
            // Draws the numeric score in the center of the gauge,
            // since Chart.js doesn't support this natively.
            id: "centerText",
            beforeDraw(chart) {
                const { ctx, chartArea: { width, height, top } } = chart;
                ctx.save();
                ctx.font = "bold 22px sans-serif";
                ctx.fillStyle = color;
                ctx.textAlign = "center";
                ctx.textBaseline = "middle";
                ctx.fillText(score, width / 2, top + height / 2);
                ctx.restore();
            },
        }],
    });
}

/**
 * Renders a simple bar chart comparing internal vs external link counts.
 */
function renderLinksChart(canvasId, internalCount, externalCount) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;

    new Chart(ctx, {
        type: "bar",
        data: {
            labels: ["Internal Links", "External Links"],
            datasets: [{
                data: [internalCount, externalCount],
                backgroundColor: ["#0d6efd", "#6c757d"],
                borderRadius: 6,
            }],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: { precision: 0 }, // whole numbers only, since these are counts
                },
            },
        },
    });
}