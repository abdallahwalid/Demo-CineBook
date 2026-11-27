const form = document.querySelector("[data-seat-form]");
if (form) {
  const count = form.querySelector("[data-seat-count]");
  const updateCount = () => {
    const total = form.querySelectorAll('input[name="seat_id"]:checked').length;
    count.textContent = `${total} ${total === 1 ? "seat" : "seats"} selected`;
  };
  form.addEventListener("change", updateCount);
  window.addEventListener("pageshow", updateCount);
  updateCount();
}
