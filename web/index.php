<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <title>SAE Séries - Catalogue</title>
    <link rel="stylesheet" href="style.css">
</head>
<body class="page-index">

<header class="nf-header fixed">
    <div class="nf-logo">SAEFLIX</div>
    <div class="nf-user">
        <span id="current-username"></span>
        <button id="logout-btn" class="btn secondary small">Déconnexion</button>
    </div>
</header>

<main class="nf-main">
    <!-- HERO / RECHERCHE -->
    <section class="hero">
        <div class="hero-content">
            <h1>Découvrez des séries à partir de simples mots-clés.</h1>
            <p>“crash avion île” → Lost, “meth desert” → Breaking Bad… fouille de texte sur sous-titres 🎯</p>

            <div class="hero-search">
                <div class="field-group">
                    <label for="search-query">Mots-clés</label>
                    <input type="text" id="search-query" placeholder="Ex : crash avion ile">
                </div>
                <div class="field-group small">
                    <label for="search-language">Langue</label>
                    <select id="search-language">
                        <option value="">Toutes</option>
                        <option value="fr">fr</option>
                        <option value="en">en</option>
                    </select>
                </div>
                <button id="search-btn" class="btn primary">Rechercher</button>
            </div>
            <p id="search-message" class="message"></p>
        </div>
    </section>

    <!-- RÉSULTATS DE RECHERCHE -->
    <section class="section">
        <h2>Résultats de recherche</h2>
        <div id="search-results" class="results-grid">
            <!-- Cartes de séries injectées ici -->
        </div>
    </section>

    <!-- RECOMMANDATIONS -->
    <section class="section">
        <div class="section-header">
            <h2>Recommandations pour vous</h2>
            <div class="reco-controls">
                <div class="field-inline">
                    <label for="min-rating">Note minimale</label>
                    <select id="min-rating">
                        <option value="3">3</option>
                        <option value="4" selected>4</option>
                        <option value="5">5</option>
                    </select>
                </div>
                <div class="field-inline">
                    <label for="reco-limit">Nb. séries</label>
                    <input type="number" id="reco-limit" value="10" min="1" max="50">
                </div>
                <button id="reco-btn" class="btn primary">Actualiser</button>
            </div>
        </div>

        <p id="reco-message" class="message"></p>
        <div id="reco-results" class="results-row">
            <!-- Cartes de recos injectées ici -->
        </div>
    </section>
</main>

<footer class="nf-footer">
    SAE – Fouille de texte sur sous-titres • Catalogue style Netflix
</footer>

<script src="app.js"></script>
</body>
</html>
