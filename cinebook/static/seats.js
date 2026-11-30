const form = document.querySelector("[data-seat-form]");
if (form) {
  const count = form.querySelector("[data-seat-count]");
  const labels = form.querySelector("[data-seat-labels]");
  const updateSummary = () => {
    const selected = [...form.querySelectorAll('input[name="seat_id"]:checked')];
    const total = selected.length;
    count.textContent = `${total} ${total === 1 ? "seat" : "seats"} selected`;
    labels.textContent = selected.map(seat => seat.getAttribute("aria-label")).join(", ");
    labels.hidden = total === 0;
  };
  form.addEventListener("change", updateSummary);
  window.addEventListener("pageshow", updateSummary);
  updateSummary();
}
