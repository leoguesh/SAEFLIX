// URL de base de ton API FastAPI
const API_BASE = "http://localhost:8000";

// Éléments DOM
const tabLogin = document.getElementById("tab-login");
const tabRegister = document.getElementById("tab-register");
const loginForm = document.getElementById("login-form");
const registerForm = document.getElementById("register-form");

const loginUsernameInput = document.getElementById("login-username");
const loginPasswordInput = document.getElementById("login-password");
const registerUsernameInput = document.getElementById("register-username");
const registerPasswordInput = document.getElementById("register-password");
const authMessage = document.getElementById("auth-message");

// Gestion utilisateur dans localStorage
function saveUser(user) {
    localStorage.setItem("sae_user", JSON.stringify(user));
}

function getUser() {
    const raw = localStorage.getItem("sae_user");
    if (!raw) return null;
    try {
        return JSON.parse(raw);
    } catch (e) {
        return null;
    }
}

// Si déjà connecté → aller direct au catalogue
document.addEventListener("DOMContentLoaded", () => {
    const user = getUser();
    if (user) {
        window.location.href = "index.php";
    }
});

// Tabs Connexion / Inscription
tabLogin.addEventListener("click", () => {
    tabLogin.classList.add("active");
    tabRegister.classList.remove("active");
    loginForm.classList.add("visible");
    registerForm.classList.remove("visible");
    authMessage.textContent = "";
    authMessage.className = "message";
});

tabRegister.addEventListener("click", () => {
    tabRegister.classList.add("active");
    tabLogin.classList.remove("active");
    registerForm.classList.add("visible");
    loginForm.classList.remove("visible");
    authMessage.textContent = "";
    authMessage.className = "message";
});

// Helper appel API
async function apiRequest(endpoint, options = {}) {
    const url = API_BASE + endpoint;
    const response = await fetch(url, {
        headers: {
            "Content-Type": "application/json",
        },
        ...options,
    });

    let data = null;
    try {
        data = await response.json();
    } catch (e) {}

    if (!response.ok) {
        const detail = data && data.detail ? data.detail : "Erreur inconnue";
        throw new Error(detail);
    }

    return data;
}

// Connexion
document.getElementById("login-btn").addEventListener("click", async () => {
    const username = loginUsernameInput.value.trim();
    const password = loginPasswordInput.value.trim();

    if (!username || !password) {
        authMessage.textContent = "Veuillez entrer un nom d'utilisateur et un mot de passe.";
        authMessage.className = "message error";
        return;
    }

    authMessage.textContent = "Connexion...";
    authMessage.className = "message";

    try {
        const user = await apiRequest("/users/login", {
            method: "POST",
            body: JSON.stringify({ username, password }),
        });
        saveUser(user);
        authMessage.textContent = "Connexion réussie, redirection...";
        authMessage.className = "message success";
        setTimeout(() => {
            window.location.href = "index.php";
        }, 700);
    } catch (err) {
        authMessage.textContent = "Erreur de connexion : " + err.message;
        authMessage.className = "message error";
    }
});

// Inscription
document.getElementById("register-btn").addEventListener("click", async () => {
    const username = registerUsernameInput.value.trim();
    const password = registerPasswordInput.value.trim();

    if (!username || !password) {
        authMessage.textContent = "Veuillez entrer un nom d'utilisateur et un mot de passe.";
        authMessage.className = "message error";
        return;
    }

    authMessage.textContent = "Inscription...";
    authMessage.className = "message";

    try {
        const user = await apiRequest("/users", {
            method: "POST",
            body: JSON.stringify({ username, password }),
        });
        saveUser(user);
        authMessage.textContent = "Compte créé ! Redirection...";
        authMessage.className = "message success";
        setTimeout(() => {
            window.location.href = "index.php";
        }, 700);
    } catch (err) {
        authMessage.textContent = "Erreur d'inscription : " + err.message;
        authMessage.className = "message error";
    }
});
