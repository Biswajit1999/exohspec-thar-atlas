"use strict";

async function loadEnsembleAllan() {
  const response = await fetch("research/ensemble-allan/summary.json");
  if (!response.ok) {
    return;
  }
  const data = await response.json();
  const select = document.getElementById("allan-scale");
  const result = document.getElementById("allan-result");
  for (const k of data.scales_epochs) {
    const row = data.summary.find(item => item.axis === "X" && item.scale_epochs === k);
    const option = document.createElement("option");
    option.value = String(k);
    option.textContent = row.averaging_min.toFixed(2) + " min";
    select.appendChild(option);
  }
  select.value = "16";
  function render() {
    const rows = data.summary.filter(row => row.scale_epochs === Number(select.value));
    result.textContent = rows.map(row =>
      row.axis + ": " + row.group_allan_median_px.toFixed(5) +
      " px group amplitude, " + row.difference_allan_median_px.toFixed(5) +
      " px group difference. " + row.min_valid_overlapping_windows +
      " overlapping windows."
    ).join(" ");
  }
  select.addEventListener("change", render);
  render();
  document.getElementById("allan-explorer").hidden = false;
}

loadEnsembleAllan().catch(() => {
  // Static measurements and downloads remain available.
});
