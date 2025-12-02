// URL de base de ton API FastAPI
const API_BASE = "http://localhost:8000";

// Récupération DOM
const usernameSpan = document.getElementById("current-username");
const logoutBtn = document.getElementById("logout-btn");

const searchQueryInput = document.getElementById("search-query");
const searchLanguageSelect = document.getElementById("search-language");
const searchBtn = document.getElementById("search-btn");
const searchMessage = document.getElementById("search-message");
const searchResultsDiv = document.getElementById("search-results");

const minRatingSelect = document.getElementById("min-rating");
const recoLimitInput = document.getElementById("reco-limit");
const recoBtn = document.getElementById("reco-btn");
const recoMessage = document.getElementById("reco-message");
const recoResultsDiv = document.getElementById("reco-results");

// Gestion utilisateur
function getUser() {
    const raw = localStorage.getItem("sae_user");
    if (!raw) return null;
    try {
        return JSON.parse(raw);
    } catch (e) {
        return null;
    }
}

function clearUser() {
    localStorage.removeItem("sae_user");
}

// Redirection si pas connecté
document.addEventListener("DOMContentLoaded", () => {
    const user = getUser();
    if (!user) {
        window.location.href = "login.php";
        return;
    }
    usernameSpan.textContent = user.username;

    // On peut lancer une première vague de recommandations au chargement
    fetchRecommendations();
});

// Déconnexion
logoutBtn.addEventListener("click", () => {
    clearUser();
    window.location.href = "login.php";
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

// ----------------- RECHERCHE -----------------
searchBtn.addEventListener("click", async () => {
    const q = searchQueryInput.value.trim();
    const lang = searchLanguageSelect.value;

    if (!q) {
        searchMessage.textContent = "Veuillez entrer au moins un mot-clé.";
        searchMessage.className = "message error";
        return;
    }

    searchMessage.textContent = "Recherche en cours...";
    searchMessage.className = "message";

    try {
        const params = new URLSearchParams({
            query: q,
            limit: "30",
        });
        if (lang) params.append("language", lang);

        const results = await apiRequest("/search?" + params.toString());
        renderSearchResults(results);

        if (results.length === 0) {
            searchMessage.textContent = "Aucun résultat trouvé.";
            searchMessage.className = "message";
        } else {
            searchMessage.textContent = `${results.length} résultat(s).`;
            searchMessage.className = "message success";
        }
    } catch (err) {
        searchMessage.textContent = "Erreur de recherche : " + err.message;
        searchMessage.className = "message error";
    }
});

function renderSearchResults(results) {
    searchResultsDiv.innerHTML = "";
    const user = getUser();
    const userId = user ? user.id : null;

    results.forEach((r) => {
        const card = document.createElement("div");
        card.className = "result-item";

        const header = document.createElement("div");
        header.className = "result-header";

        const left = document.createElement("div");
        const title = document.createElement("div");
        title.className = "result-title";
        title.textContent = r.series_name;

        const meta = document.createElement("div");
        meta.className = "result-meta";
        const parts = [];
        if (r.season != null) parts.push(`Saison ${r.season}`);
        if (r.episode_number != null) parts.push(`Episode ${r.episode_number}`);
        parts.push(`Langue : ${r.language}`);
        meta.textContent = parts.join(" • ");

        left.appendChild(title);
        left.appendChild(meta);

        const score = document.createElement("div");
        score.className = "result-score";
        score.textContent = "Score : " + r.score.toFixed(0);

        header.appendChild(left);
        header.appendChild(score);

        const excerpt = document.createElement("div");
        excerpt.className = "result-excerpt";
        excerpt.textContent = r.excerpt;

        const desc = document.createElement("div");
        desc.className = "result-description";
        desc.textContent = r.description || "Pas de description disponible.";

        card.appendChild(header);
        card.appendChild(excerpt);
        card.appendChild(desc);

        // Bloc notation
        if (userId !== null) {
            const actions = document.createElement("div");
            actions.className = "result-actions";

            const label = document.createElement("span");
            label.textContent = "Ta note :";

            const select = document.createElement("select");
            [1, 2, 3, 4, 5].forEach((n) => {
                const opt = document.createElement("option");
                opt.value = n;
                opt.textContent = n;
                select.appendChild(opt);
            });

            const btn = document.createElement("button");
            btn.className = "btn small secondary";
            btn.textContent = "Noter";

            btn.addEventListener("click", async () => {
                try {
                    await apiRequest("/ratings", {
                        method: "POST",
                        body: JSON.stringify({
                            user_id: userId,
                            series_id: r.series_id,
                            rating: parseInt(select.value, 10),
                        }),
                    });
                    alert("Note enregistrée !");
                } catch (err) {
                    alert("Erreur lors de l'enregistrement de la note : " + err.message);
                }
            });

            actions.appendChild(label);
            actions.appendChild(select);
            actions.appendChild(btn);
            card.appendChild(actions);
        }

        searchResultsDiv.appendChild(card);
    });
}

// ----------------- RECOMMANDATIONS -----------------
async function fetchRecommendations() {
    const user = getUser();
    if (!user) return;

    const minRating = minRatingSelect.value;
    const limit = recoLimitInput.value || "10";

    recoMessage.textContent = "Calcul des recommandations...";
    recoMessage.className = "message";

    try {
        const params = new URLSearchParams({
            min_rating: minRating,
            limit: limit,
        });
        const results = await apiRequest(`/users/${user.id}/recommendations?` + params.toString());
        renderRecoResults(results);

        if (results.length === 0) {
            recoMessage.textContent = "Aucune recommandation pour l'instant. Note quelques séries d'abord !";
            recoMessage.className = "message";
        } else {
            recoMessage.textContent = `${results.length} recommandation(s).`;
            recoMessage.className = "message success";
        }
    } catch (err) {
        recoMessage.textContent = "Erreur de recommandation : " + err.message;
        recoMessage.className = "message error";
    }
}

recoBtn.addEventListener("click", fetchRecommendations);

function renderRecoResults(results) {
    recoResultsDiv.innerHTML = "";

    results.forEach((r) => {
        const card = document.createElement("div");
        card.className = "result-item";

        const header = document.createElement("div");
        header.className = "result-header";

        const left = document.createElement("div");
        const title = document.createElement("div");
        title.className = "result-title";
        title.textContent = r.series_name;

        const meta = document.createElement("div");
        meta.className = "result-meta";
        meta.textContent = r.original_name
            ? `Titre original : ${r.original_name}`
            : "Titre original inconnu";

        left.appendChild(title);
        left.appendChild(meta);

        const score = document.createElement("div");
        score.className = "result-score";
        score.textContent = "Similarité : " + r.score.toFixed(4);

        header.appendChild(left);
        header.appendChild(score);

        const desc = document.createElement("div");
        desc.className = "result-description";
        desc.textContent = r.description || "Pas de description.";

        card.appendChild(header);
        card.appendChild(desc);

        recoResultsDiv.appendChild(card);
    });
}
