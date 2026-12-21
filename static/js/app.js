// Stop the due date being earlier than the start date.
const start = document.getElementById("id_start_date");
const due = document.getElementById("id_due_date");
if (start && due) {
  const sync = () => { due.min = start.value; };
  start.addEventListener("change", sync);
  sync();
}
// Hide success messages after 4 seconds.
setTimeout(() => {
  document.querySelectorAll(".alert").forEach(a => bootstrap.Alert.getOrCreateInstance(a).close());
}, 4000);
