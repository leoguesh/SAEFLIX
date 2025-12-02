<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <title>SAE Séries - Connexion</title>
    <link rel="stylesheet" href="style.css">
</head>
<body class="page-login">

<header class="nf-header">
    <div class="nf-logo">SAEFLIX</div>
</header>

<section id="auth-section">
    <div class="auth-overlay"></div>
    <div class="auth-box">
        <h2>Connexion / Inscription</h2>

        <div class="tabs">
            <button id="tab-login" class="tab-button active">Connexion</button>
            <button id="tab-register" class="tab-button">Inscription</button>
        </div>

        <div id="login-form" class="auth-form visible">
            <label for="login-username">Nom d'utilisateur</label>
            <input type="text" id="login-username" placeholder="ex : alice">

            <label for="login-password">Mot de passe</label>
            <input type="password" id="login-password" placeholder="Votre mot de passe">

            <button id="login-btn">Se connecter</button>
        </div>

        <div id="register-form" class="auth-form">
            <label for="register-username">Nom d'utilisateur</label>
            <input type="text" id="register-username" placeholder="ex : bob">

            <label for="register-password">Mot de passe</label>
            <input type="password" id="register-password" placeholder="Choisissez un mot de passe">

            <button id="register-btn">Créer un compte</button>
        </div>

        <p id="auth-message" class="message"></p>
    </div>
</section>

<script src="login.js"></script>
</body>
</html>
