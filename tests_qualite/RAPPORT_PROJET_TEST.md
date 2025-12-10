# Rapport de Test et Qualité - Projet AssurMaghrebia

## 1. Objectif du Projet
Ce projet vise à concevoir, exécuter et documenter une stratégie de test complète pour l'application **AssurMaghrebia** (Plateforme de gestion d'assurance).
L'objectif est de garantir que l'application est fiable, performante et répond aux besoins métier (demande de devis, gestion des polices, etc.).

Nous allons vérifier :
*   La conformité fonctionnelle (Création de devis, Authentification).
*   La qualité du code (Audit statique).
*   L'expérience utilisateur (Tests UI automatisés).

## 2. Stratégie de Test

### 2.1 Application à Tester
**Nom** : AssurMaghrebia
**Type** : Application Web (Django)
**Contexte** : Application de gestion d'assurance permettant aux clients de demander des devis et de gérer leurs documents.

### 2.2 Types de Tests
Nous avons adopté une approche hybride :
1.  **Tests "Boîte Blanche" (Unitaires)** : Vérification de la logique métier (calculs de primes) directement dans le code Python.
2.  **Tests "Boîte Noire" (Fonctionnels/UI)** : Simulation d'un parcours utilisateur complet via Selenium sans connaître le code interne.
3.  **Tests de Qualité** : Analyse statique du code pour détecter les mauvaises pratiques.

### 2.3 Outils Sélectionnés
*   **Selenium** : Pour l'automatisation des tests d'interface (UI).
*   **Pytest / Unittest** : Pour les tests unitaires backend Django.
*   **Pylint** : Pour l'analyse de la qualité du code.
*   **Git** : Gestion de version.

## 3. Scénarios de Test

### 3.1 Scénarios Fonctionnels (UI - Selenium)

**Scénario 1 : Demande de Devis Automobile (Parcours Client)**
*   **Objectif** : Vérifier qu'un utilisateur connecté peut générer un nouveau devis.
*   **Pré-requis** : Utilisateur inscrit et connecté.
*   **Étapes** :
    1.  Naviguer vers la page "Demander un Devis".
    2.  Remplir le formulaire (Marque: Peugeot, Valeur: 30000, Usage: Privé...).
    3.  Soumettre le formulaire.
    4.  Vérifier que le devis apparaît dans la liste avec le montant correct.
*   **Résultat Attendu** : Redirection vers la liste des devis, présence du devis créé.

**Scénario 2 : Authentification**
*   **Objectif** : Vérifier la sécurité de l'accès.
*   **Étapes** :
    1.  Tenter d'accéder au dashboard sans connexion -> Redirection Login.
    2.  Saisir identifiants valides -> Accès Dashboard.

### 3.2 Scénarios Unitaires (Backend)

**Scénario 3 : Logique de Calcul de Prime**
*   **Objectif** : Valider la formule mathématique de l'assurance.
*   **Données** : Valeur voiture = 20,000 DT.
*   **Vérification** : La prime calculée doit correspondre exactement à la formule (ex: `valeur * 0.05 + base`).

## 4. Résultats et Analyse de Couverture

### 4.1 Tests Fonctionnels (Selenium) -> ✅ SUCCÈS
*   **Scénario** : Demande de devis Auto complet.
*   **Résultat** : Le robot a réussi à se connecter, remplir le formulaire, et le devis a été généré avec succès.
*   **Preuve** : Vidéo de démonstration et présence du devis dans la liste avec le message "Succès Total".

### 4.2 Tests Unitaires (Backend) -> ✅ SUCCÈS
*   **Scénario** : Calcul des primes et validité.
*   **Résultat** : 2/2 tests passés en 0.6s.
*   **Détail** : La logique métier (Prime Annuelle = Mensuelle * 12) est vérifiée et robuste.

### 4.3 Performance (Charge) -> ✅ EXCELLENT
*   **Protocole** : Simulation de 100 requêtes avec 10 utilisateurs simultanés.
*   **Temps moyen de réponse** : **0.0138 secondes**.
*   **Résistance** : L'application supporte la charge sans erreur (Status 200 OK partout).

### 4.4 Qualité du Code (Audit Statique) -> ⚠️ À AMÉLIORER
*   **Outil** : Pylint.
*   **Note obtenue** : **3.74/10**.
*   **Défauts majeurs identifiés** :
    *   **Style** : Lignes trop longues (>100 caractères) et espaces finaux inutiles.
    *   **Architecture** : Import circulaire détecté entre `devis_models` et `models`.
    *   **Duplication** : Code similaire détecté dans `admin.py` et `devis_views.py` (création de police).
*   **Action Corrective** : Une refactorisation est nécessaire pour extraire la logique de création de police dans un service dédié.

### 4.5 Audit de Sécurité (Django Check)
*   **Commande** : `python manage.py check --deploy`
*   **Warnings Identifiés** : 6 (dont SSL, HSTS, Cookie Secure).
*   **Analyse** :
    *   Les alertes SSL/HTTPS sont normales car l'application tourne en environnement de développement local (`http://127.0.0.1`).
    *   **Correction appliquée** : Création du dossier `static/` manquant pour résoudre le warning `staticfiles.W004`.

### 4.6 Tests d'Intégration API (Simulés) -> ✅ SUCCÈS
*   **Objectif** : Vérifier la disponibilité et le comportement HTTP (Codes 200, 302, 404, 403).
*   **Résultat** : Toutes les routes critiques (Login, Accueil) répondent correctement.
*   **Protection** : Les redirections de sécurité (302) sont actives pour les pages protégées.

### 4.7 Tests de Pénétration (Pentest Automatisé) -> ✅ SUCCÈS
*   **Test CSRF** : Le serveur rejette bien toute requête POST forcée sans token (Code 403 Forbidden). C'est une protection majeure.
*   **Test Injection XSS** : Les tentatives d'injection de scripts dans le formulaire de login sont neutralisées (Code 200, pas de crash 500 et échappement des caractères).

## 5. Conclusion
Le projet a permis de mettre en place une pipeline de tests complète ("Full Stack Testing") :
1.  **UI/Fonctionnel** : Selenium
2.  **Backend** : Unittest
3.  **Performance** : Charge
4.  **Qualité** : Pylint Audit
5.  **Sécurité** : Pentest automatisé

L'application **AssurMaghrebia** démontre une robustesse satisfaisante pour un environnement de pré-production.

