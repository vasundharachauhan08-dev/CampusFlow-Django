// Small bits of JavaScript for the project (kept simple on purpose).

// 1) Ask "Are you sure?" before dangerous actions (delete / cancel).
//    Any form with data-confirm="message" shows a confirm box first.
document.querySelectorAll("form[data-confirm]").forEach(function (form) {
  form.addEventListener("submit", function (e) {
    if (!confirm(form.dataset.confirm)) e.preventDefault();
  });
});

// 2) Auto-hide success / info alerts after 5 seconds.
setTimeout(function () {
  document.querySelectorAll(".alert-success, .alert-info").forEach(function (a) {
    bootstrap.Alert.getOrCreateInstance(a).close();
  });
}, 5000);

// 3) Live table search on admin pages: <input data-table-filter="#tableId">
document.querySelectorAll("[data-table-filter]").forEach(function (input) {
  input.addEventListener("input", function () {
    var q = input.value.toLowerCase();
    document.querySelectorAll(input.dataset.tableFilter + " tbody tr").forEach(function (row) {
      row.style.display = row.textContent.toLowerCase().includes(q) ? "" : "none";
    });
  });
});
