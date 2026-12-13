const $ = id => document.getElementById(id);
const file = $("file"), drop = $("drop");
if (file) {
  const show = () => {
    const f = file.files[0];
    $("preview").hidden = !f;
    if (f) $("preview").src = URL.createObjectURL(f);
  };
  file.onchange = show;
  drop.ondragover = e => { e.preventDefault(); drop.classList.add("over"); };
  drop.ondragleave = () => drop.classList.remove("over");
  drop.ondrop = e => {
    e.preventDefault(); drop.classList.remove("over");
    file.files = e.dataTransfer.files; show();
  };
  $("form").onsubmit = () => { $("loading").hidden = false; };
}
if ($("pie") && window.Chart) {
  const p = $("pie").dataset, days = JSON.parse($("bars").dataset.days);
  new Chart($("pie"), { type: "doughnut", data: { labels: ["Accepted", "Defective"],
    datasets: [{ data: [+p.good, +p.bad], backgroundColor: ["#1f5fd6", "#c92a2a"] }] } });
  new Chart($("bars"), { type: "bar", data: { labels: days.map(d => d.d), datasets: [
    { label: "Accepted", data: days.map(d => d.good), backgroundColor: "#1f5fd6" },
    { label: "Defective", data: days.map(d => d.bad), backgroundColor: "#c92a2a" }] },
    options: { scales: { y: { beginAtZero: true, ticks: { precision: 0 } } } } });
}
