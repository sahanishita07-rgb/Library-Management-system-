// Open and close the sidebar on small screens
document.getElementById("menu").onclick = () =>
  document.getElementById("sidebar").classList.toggle("open");

// Ask before deleting
document.querySelectorAll("form[data-confirm]").forEach(form => {
  form.onsubmit = () => confirm(form.dataset.confirm);
});

// Live search over every table on the page (history and reports)
document.querySelectorAll(".filter").forEach(box => {
  box.oninput = () => {
    const query = box.value.toLowerCase();
    document.querySelectorAll("table tr").forEach(row => {
      if (row.querySelector("th")) return;
      row.hidden = !row.textContent.toLowerCase().includes(query);
    });
  };
});

// Dashboard charts; skipped if the Chart.js CDN is unreachable
function drawChart(id, type, labels, data) {
  if (!window.Chart) return;
  new Chart(document.getElementById(id), {
    type,
    data: { labels, datasets: [{ label: "Copies", data, backgroundColor: ["#14284b", "#8fb2ee", "#2d5aa0", "#aab3c5"] }] },
    options: { plugins: { legend: { display: type === "doughnut" } } }
  });
}
