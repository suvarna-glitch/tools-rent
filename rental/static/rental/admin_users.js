document.addEventListener("DOMContentLoaded", function() {
  const modal = document.getElementById("confirm-modal");
  const confirmMessage = document.getElementById("confirm-message");
  const confirmYes = document.getElementById("confirm-yes");
  const confirmNo = document.getElementById("confirm-no");
  const searchInput = document.getElementById("searchInput");

  let selectedUserId = null;
  let allUsers = []; // store fetched users

  function getCSRFToken() {
    const name = 'csrftoken';
    const cookies = document.cookie.split(';');
    for (let cookie of cookies) {
      const c = cookie.trim();
      if (c.startsWith(name + '=')) return decodeURIComponent(c.substring(name.length + 1));
    }
    const hidden = document.querySelector('input[name="csrfmiddlewaretoken"]');
    if (hidden) return hidden.value;
    return '';
  }

  // Fetch users from API
  function fetchUsers() {
    fetch("/api/users/")
      .then(res => res.json())
      .then(data => {
        allUsers = Array.isArray(data.users) ? data.users : [];
        renderTables(allUsers);
      })
      .catch(err => console.error(err));
  }

  // Render tables based on user list
  function renderTables(users) {
    const activeBody = document.querySelector("#active-users-table tbody");
    const inactiveBody = document.querySelector("#inactive-users-table tbody");
    activeBody.innerHTML = "";
    inactiveBody.innerHTML = "";

    let hasActive = false;
    let hasInactive = false;

    users.forEach(u => {
      const btnText = u.is_active ? 'Inactivate' : 'Activate';
      const rowHtml = `
        <tr>
          <td>${u.id}</td>
          <td>${escapeHtml(u.first_name)} ${escapeHtml(u.last_name)}</td>
          <td>${escapeHtml(u.email)}</td>
          <td>${escapeHtml(u.phone || '')}</td>
          <td>
            <button class="action-btn" data-id="${u.id}" data-active="${u.is_active}">
              ${btnText}
            </button>
          </td>
        </tr>
      `;
      if (u.is_active) {
        hasActive = true;
        activeBody.insertAdjacentHTML('beforeend', rowHtml);
      } else {
        hasInactive = true;
        inactiveBody.insertAdjacentHTML('beforeend', rowHtml);
      }
    });

    if (!hasActive) activeBody.innerHTML = `<tr><td colspan="5" style="text-align:center;color:#777;">No active users found.</td></tr>`;
    if (!hasInactive) inactiveBody.innerHTML = `<tr><td colspan="5" style="text-align:center;color:#777;">No inactive users found.</td></tr>`;

    attachActionButtons();
  }

  // Action buttons for activate/inactivate
  function attachActionButtons() {
    document.querySelectorAll(".action-btn").forEach(btn => {
      btn.removeEventListener('click', onActionClick);
      btn.addEventListener('click', onActionClick);
    });
  }

  function onActionClick(e) {
    const btn = e.currentTarget;
    selectedUserId = btn.dataset.id;
    const isActive = btn.dataset.active === 'true';
    const action = isActive ? 'inactivate' : 'activate';
    confirmMessage.textContent = `Are you sure you want to ${action} this user?`;
    modal.style.display = 'flex';
    confirmYes.focus();
  }

  confirmYes.addEventListener('click', function() {
    if (!selectedUserId) return;
    confirmYes.disabled = true;
    fetch(`/api/users/toggle/${selectedUserId}/`, {
      method: 'POST',
      headers: {
        'X-CSRFToken': getCSRFToken(),
        'X-Requested-With': 'XMLHttpRequest'
      },
      credentials: 'same-origin'
    })
    .then(res => {
      confirmYes.disabled = false;
      if (!res.ok) throw new Error("Request failed: " + res.status);
      return res.json();
    })
    .then(() => {
      modal.style.display = 'none';
      selectedUserId = null;
      fetchUsers();
    })
    .catch(err => {
      console.error(err);
      alert("Action failed. Check console for details.");
      confirmYes.disabled = false;
      modal.style.display = 'none';
    });
  });

  confirmNo.addEventListener('click', () => {
    selectedUserId = null;
    modal.style.display = 'none';
  });

  // Tab switching
  document.querySelectorAll(".tab-btn").forEach(btn => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
      document.querySelectorAll(".tab-content").forEach(c => c.classList.remove("active"));
      btn.classList.add("active");
      document.getElementById(btn.dataset.tab).classList.add("active");
    });
  });

  // Client-side search
  searchInput.addEventListener('input', function() {
    const query = this.value.toLowerCase();
    const filtered = allUsers.filter(u => 
      (u.first_name + ' ' + u.last_name).toLowerCase().includes(query) || 
      u.email.toLowerCase().includes(query)
    );
    renderTables(filtered);
  });

  function escapeHtml(str) {
    if (!str) return '';
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#039;');
  }

  fetchUsers();
});
