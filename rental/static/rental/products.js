document.addEventListener("DOMContentLoaded", () => {
  const modal = document.getElementById("booking-modal");
  const closeModal = document.getElementById("close-modal");
  const modalImg = document.getElementById("modal-image");
  const modalName = document.getElementById("modal-name");
  const modalDesc = document.getElementById("modal-desc");
  const modalPrice = document.getElementById("modal-price");
  const modalTotal = document.getElementById("modal-total");
  const confirmBooking = document.getElementById("confirm-booking");

  const urlParams = new URLSearchParams(window.location.search);
  const startDate = new Date(urlParams.get("start_date"));
  const endDate = new Date(urlParams.get("end_date"));
  const days = (endDate - startDate) / (1000 * 3600 * 24);

  document.querySelectorAll(".rent-btn").forEach(btn => {
    btn.addEventListener("click", () => {
      const name = btn.dataset.name;
      const price = parseFloat(btn.dataset.price);
      const image = btn.dataset.image;
      const desc = btn.dataset.desc;
      const id = btn.dataset.id;

      modalImg.src = image;
      modalName.textContent = name;
      modalDesc.textContent = desc;
      modalPrice.textContent = price.toFixed(2);
      modalTotal.textContent = (price * days).toFixed(2);

      confirmBooking.href = `/confirm/${id}/?start_date=${urlParams.get("start_date")}&end_date=${urlParams.get("end_date")}&total=${(price * days).toFixed(2)}`;

      modal.style.display = "flex";
    });
  });

  closeModal.addEventListener("click", () => modal.style.display = "none");
  window.addEventListener("click", e => {
    if (e.target === modal) modal.style.display = "none";
  });
});


document.addEventListener("DOMContentLoaded", () => {
  const startDate = document.getElementById("start_date");
  const endDate = document.getElementById("end_date");
  const today = new Date().toISOString().split("T")[0];

  // Prevent selecting past dates
  startDate.min = today;
  endDate.min = today;

  // Auto-update end date min value after choosing start
  startDate.addEventListener("change", () => {
    endDate.min = startDate.value;
    if (endDate.value < startDate.value) {
      endDate.value = startDate.value;
    }
    reloadProducts();
  });

  // Auto reload products when end date changes
  endDate.addEventListener("change", reloadProducts);

  function reloadProducts() {
    const url = new URL(window.location.href);
    url.searchParams.set("start_date", startDate.value);
    url.searchParams.set("end_date", endDate.value);
    window.location.href = url.toString();
  }
});

document.addEventListener("DOMContentLoaded", () => {
  const today = new Date();
  const tomorrow = new Date();
  tomorrow.setDate(today.getDate() + 1);

  // ✅ Local date formatting (fixes date shifting issue)
  const formatDate = (d) => {
    const year = d.getFullYear();
    const month = String(d.getMonth() + 1).padStart(2, "0");
    const day = String(d.getDate()).padStart(2, "0");
    return `${year}-${month}-${day}`;
  };

  // Get current URL and dates
  const params = new URLSearchParams(window.location.search);
  const start = params.get("start_date") || formatDate(today);
  const end = params.get("end_date") || formatDate(tomorrow);

  // Initialize Flatpickr
  flatpickr("#dateRange", {
    mode: "range",
    dateFormat: "Y-m-d",
    minDate: "today",
    defaultDate: [start, end],
    onClose: (selectedDates) => {
      if (selectedDates.length === 2) {
        const startDate = formatDate(selectedDates[0]);
        const endDate = formatDate(selectedDates[1]);
        const url = new URL(window.location.href);
        url.searchParams.set("start_date", startDate);
        url.searchParams.set("end_date", endDate);
        window.location.href = url.toString();
      }
    },
  });
});
