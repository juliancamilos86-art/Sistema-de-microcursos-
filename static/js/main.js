// ==========================================
// FUNCIONES GLOBALES Y UTILIDADES
// ==========================================

// Verificar si el usuario está autenticado (versión corregida)
function verificarAutenticacion() {
    const token = localStorage.getItem('token');

    // Si NO hay token → redirige
    if (!token) {
        window.location.href = '/login-page';
        return false;
    }

    // Si hay token → NO redirige, permite cargar dashboard
    return true;
}

// Logout
document.addEventListener('DOMContentLoaded', () => {
    const logoutBtn = document.getElementById('logoutBtn');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', (e) => {
            e.preventDefault();
            localStorage.removeItem('token');
            window.location.href = '/login-page';
        });
    }
});

// ==========================================
// LOGIN
// ==========================================
const loginForm = document.getElementById('loginForm');
if (loginForm) {
    loginForm.addEventListener('submit', async (e) => {
        e.preventDefault();

        const loginBtn = document.getElementById('loginBtn');
        const originalText = loginBtn.innerHTML;
        loginBtn.disabled = true;
        loginBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Iniciando...';

        const data = {
            email: loginForm.email.value,
            password: loginForm.password.value
        };

        try {
            const response = await fetch('/api/auth/login', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(data)
            });

            const result = await response.json();

            if (response.ok) {
                localStorage.setItem('token', result.access_token);
                mostrarAlerta(result.msg, 'success');

                setTimeout(() => {
                    window.location.href = '/dashboard-page';
                }, 800);
            } else {
                mostrarAlerta(result.msg, 'danger');
                loginBtn.disabled = false;
                loginBtn.innerHTML = originalText;
            }
        } catch {
            mostrarAlerta('Error al conectar con el servidor', 'danger');
            loginBtn.disabled = false;
            loginBtn.innerHTML = originalText;
        }
    });
}

// ==========================================
// REGISTRO
// ==========================================
const registerForm = document.getElementById('registerForm');
if (registerForm) {
    registerForm.addEventListener('submit', async (e) => {
        e.preventDefault();

        const registerBtn = document.getElementById('registerBtn');
        const originalText = registerBtn.innerHTML;
        registerBtn.disabled = true;
        registerBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Registrando...';

        const data = {
            nombre: registerForm.nombre.value,
            email: registerForm.email.value,
            password: registerForm.password.value
        };

        if (data.password.length < 6) {
            mostrarAlerta('La contraseña debe tener al menos 6 caracteres', 'warning');
            registerBtn.disabled = false;
            registerBtn.innerHTML = originalText;
            return;
        }

        try {
            const response = await fetch('/api/auth/register', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(data)
            });

            const result = await response.json();

            if (response.ok) {
                mostrarAlerta('¡Registro exitoso! Redirigiendo...', 'success');
                setTimeout(() => window.location.href = '/login-page', 1500);
            } else {
                mostrarAlerta(result.msg, 'danger');
                registerBtn.disabled = false;
                registerBtn.innerHTML = originalText;
            }
        } catch {
            mostrarAlerta('Error al conectar con el servidor', 'danger');
            registerBtn.disabled = false;
            registerBtn.innerHTML = originalText;
        }
    });
}

// ==========================================
// ALERTAS
// ==========================================
function mostrarAlerta(mensaje, tipo) {
    const container = document.getElementById('alertContainer');

    const html = `
        <div class="alert alert-${tipo} alert-dismissible fade show" role="alert">
            <i class="fas fa-${getIconForType(tipo)} me-2"></i>${mensaje}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    `;

    if (!container) {
        const temp = document.createElement('div');
        temp.className = 'container mt-3';
        temp.innerHTML = html;
        document.body.prepend(temp);

        setTimeout(() => temp.remove(), 5000);
        return;
    }

    container.innerHTML = html;

    setTimeout(() => {
        const alert = container.querySelector('.alert');
        if (alert) alert.remove();
    }, 5000);
}

function getIconForType(tipo) {
    switch (tipo) {
        case 'success': return 'check-circle';
        case 'danger': return 'exclamation-circle';
        case 'warning': return 'exclamation-triangle';
        default: return 'info-circle';
    }
}

// ==========================================
// FETCH CON TOKEN
// ==========================================
async function fetchConToken(url, options = {}) {
    const token = localStorage.getItem('token');

    const headers = {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`,
        ...(options.headers || {})
    };

    const response = await fetch(url, { ...options, headers });

    if (response.status === 401) {
        localStorage.removeItem('token');
        window.location.href = '/login-page';
        return null;
    }

    return response;
}

// ==========================================
// UTILIDADES
// ==========================================
function formatearFecha(fechaString) {
    if (!fechaString) return '-';
    return new Date(fechaString).toLocaleString('es-ES');
}

console.log('✅ main.js cargado correctamente');
