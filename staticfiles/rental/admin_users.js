document.addEventListener('DOMContentLoaded', () => {
    const activeTable = document.querySelector('#active-users-table tbody');
    const inactiveTable = document.querySelector('#inactive-users-table tbody');
    const modal = document.getElementById('confirm-modal');
    const confirmMessage = document.getElementById('confirm-message');
    const confirmYes = document.getElementById('confirm-yes');
    const confirmNo = document.getElementById('confirm-no');

    let currentUserId = null;

    function getCSRFToken() {
        return document.querySelector('[name=csrfmiddlewaretoken]').value;
    }

    function fetchUsers() {
        fetch('/api/users/')
            .then(res => res.json())
            .then(data => {
                activeTable.innerHTML = '';
                inactiveTable.innerHTML = '';

                data.users.forEach(user => {
                    const row = document.createElement('tr');
                    row.innerHTML = `
                        <td>${user.id}</td>
                        <td>${user.first_name} ${user.last_name}</td>
                        <td>${user.email}</td>
                        <td>${user.phone}</td>
                        <td>
                          <button class="toggle-btn" data-id="${user.id}" data-active="${user.is_active}">
                            ${user.is_active ? 'Inactivate' : 'Activate'}
                          </button>
                        </td>
                    `;
                    if(user.is_active) activeTable.appendChild(row);
                    else inactiveTable.appendChild(row);
                });

                attachToggleEvents();
            });
    }

    function attachToggleEvents() {
        document.querySelectorAll('.toggle-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                currentUserId = btn.dataset.id;
                const action = btn.dataset.active === 'true' ? 'inactivate' : 'activate';
                confirmMessage.textContent = `Are you sure you want to ${action} this user?`;
                modal.style.display = 'block';
                confirmYes.dataset.id = currentUserId;
                confirmYes.dataset.action = action;
            });
        });
    }

    confirmYes.addEventListener('click', () => {
        fetch(`/api/users/toggle/${currentUserId}/`, {
            method: 'POST',
            headers: {'X-CSRFToken': getCSRFToken()},
        })
        .then(res => res.json())
        .then(data => {
            modal.style.display = 'none';
            fetchUsers();
        });
    });

    confirmNo.addEventListener('click', () => {
        modal.style.display = 'none';
    });

    fetchUsers();
});
