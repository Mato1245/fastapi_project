// ---------- Helpers ----------

function getCookie(name) {
    const match = document.cookie
        .split('; ')
        .find(row => row.startsWith(name + '='));
    return match ? decodeURIComponent(match.split('=')[1]) : null;
}

function deleteCookie(name) {
    document.cookie = `${name}=; path=/; expires=Thu, 01 Jan 1970 00:00:00 GMT`;
}

function authHeaders() {
    return {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${getCookie('access_token')}`
    };
}

async function showError(response, fallback) {
    try {
        const data = await response.json();
        const detail = Array.isArray(data.detail)
            ? data.detail.map(d => d.msg).join('\n')
            : data.detail;
        showToast(detail || fallback, 'error');
    } catch {
        showToast(fallback, 'error');
    }
}

function showToast(message, type = 'success') {
    let region = document.querySelector('.toast-region');
    if (!region) {
        region = document.createElement('div');
        region.className = 'toast-region';
        region.setAttribute('aria-live', 'polite');
        document.body.appendChild(region);
    }

    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.textContent = message;
    region.appendChild(toast);
    window.setTimeout(() => toast.remove(), 4200);
}

function setSubmitting(form, submitting, label) {
    const button = form.querySelector('[type="submit"]');
    if (!button) return;
    button.disabled = submitting;
    button.textContent = submitting ? 'Please wait...' : label;
}

function logout() {
    deleteCookie('access_token');
    window.location.href = '/auth/login-page';
}


// ---------- Login ----------

const loginForm = document.getElementById('loginForm');
if (loginForm) {
    loginForm.addEventListener('submit', async (event) => {
        event.preventDefault();
        setSubmitting(loginForm, true, 'Log in');

        // OAuth2PasswordRequestForm expects form data, not JSON
        const payload = new URLSearchParams(new FormData(loginForm));

        try {
            const response = await fetch('/auth/token', {
                method: 'POST',
                headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
                body: payload.toString()
            });

            if (response.ok) {
                const data = await response.json();
                document.cookie = `access_token=${data.access_token}; path=/; SameSite=Lax`;
                window.location.href = '/todos/todo-page';
            } else {
                await showError(response, 'Login failed.');
            }
        } catch (error) {
            console.error(error);
            showToast('Something went wrong. Please try again.', 'error');
        } finally {
            if (loginForm.isConnected) setSubmitting(loginForm, false, 'Log in');
        }
    });
}


// ---------- Register ----------

const registerForm = document.getElementById('registerForm');
if (registerForm) {
    registerForm.addEventListener('submit', async (event) => {
        event.preventDefault();

        const data = Object.fromEntries(new FormData(registerForm).entries());

        if (data.password !== data.password2) {
            showToast('Passwords do not match.', 'error');
            document.getElementById('regPassword2').focus();
            return;
        }
        setSubmitting(registerForm, true, 'Create account');

        const payload = {
            email: data.email,
            username: data.username,
            first_name: data.first_name,
            last_name: data.last_name,
            role: data.role,
            phone_number: data.phone_number,
            password: data.password
        };

        try {
            const response = await fetch('/auth/', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });

            if (response.ok) {
                window.location.href = '/auth/login-page';
            } else {
                await showError(response, 'Registration failed.');
            }
        } catch (error) {
            console.error(error);
            showToast('Something went wrong. Please try again.', 'error');
        } finally {
            if (registerForm.isConnected) setSubmitting(registerForm, false, 'Create account');
        }
    });
}


// ---------- Add todo ----------

const todoForm = document.getElementById('todoForm');
if (todoForm) {
    todoForm.addEventListener('submit', async (event) => {
        event.preventDefault();
        setSubmitting(todoForm, true, 'Create task');

        const data = Object.fromEntries(new FormData(todoForm).entries());
        const payload = {
            title: data.title,
            description: data.description,
            priority: parseInt(data.priority),
            complete: false
        };

        try {
            const response = await fetch('/todos/todo', {
                method: 'POST',
                headers: authHeaders(),
                body: JSON.stringify(payload)
            });

            if (response.ok) {
                window.location.href = '/todos/todo-page';
            } else if (response.status === 401) {
                logout();
            } else {
                await showError(response, 'Could not add todo.');
            }
        } catch (error) {
            console.error(error);
            showToast('Something went wrong. Please try again.', 'error');
        } finally {
            if (todoForm.isConnected) setSubmitting(todoForm, false, 'Create task');
        }
    });
}


// ---------- Edit and delete todo ----------

const editTodoForm = document.getElementById('editTodoForm');
if (editTodoForm) {
    const todoId = editTodoForm.dataset.todoId;

    editTodoForm.addEventListener('submit', async (event) => {
        event.preventDefault();
        setSubmitting(editTodoForm, true, 'Save changes');

        const data = Object.fromEntries(new FormData(editTodoForm).entries());
        const payload = {
            title: data.title,
            description: data.description,
            priority: parseInt(data.priority),
            complete: data.complete === 'on'   // unchecked boxes are left out of FormData
        };

        try {
            const response = await fetch(`/todos/todo/${todoId}`, {
                method: 'PUT',
                headers: authHeaders(),
                body: JSON.stringify(payload)
            });

            if (response.ok) {
                window.location.href = '/todos/todo-page';
            } else if (response.status === 401) {
                logout();
            } else {
                await showError(response, 'Could not update todo.');
            }
        } catch (error) {
            console.error(error);
            showToast('Something went wrong. Please try again.', 'error');
        } finally {
            if (editTodoForm.isConnected) setSubmitting(editTodoForm, false, 'Save changes');
        }
    });

    const deleteButton = document.getElementById('deleteButton');
    deleteButton.addEventListener('click', async () => {
        if (!confirm('Delete this todo?')) return;

        try {
            const response = await fetch(`/todos/todo/${todoId}`, {
                method: 'DELETE',
                headers: authHeaders()
            });

            if (response.ok) {
                window.location.href = '/todos/todo-page';
            } else if (response.status === 401) {
                logout();
            } else {
                await showError(response, 'Could not delete todo.');
            }
        } catch (error) {
            console.error(error);
            showToast('Something went wrong. Please try again.', 'error');
        }
    });
}


// ---------- Shared form behavior ----------

const descriptionField = document.getElementById('description');
const descriptionCount = document.getElementById('descriptionCount');
if (descriptionField && descriptionCount) {
    const updateCount = () => {
        descriptionCount.textContent = `${descriptionField.value.length} / 100`;
    };
    descriptionField.addEventListener('input', updateCount);
    updateCount();
}


// ---------- Navbar logout ----------

const logoutLink = document.getElementById('logoutLink');
if (logoutLink) {
    logoutLink.addEventListener('click', (event) => {
        event.preventDefault();
        logout();
    });
}