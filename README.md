# 🏢 AssurMaghrebia - Application de Gestion d'Assurance

Application web Django pour la gestion d'assurances (Auto, Habitation, Santé, Voyage).

---

## 🚀 Démarrage Rapide

### 1. Installer les dépendances
```bash
pip install -r requirements.txt
```

### 2. Lancer le serveur
```bash
python manage.py runserver
```

### 3. Accéder à l'application
- **Site web :** http://127.0.0.1:8000/
- **Administration :** http://127.0.0.1:8000/admin/

---

## 👥 Fonctionnalités

### Pour les Clients
- Demander un devis d'assurance
- Consulter ses devis et polices
- Déclarer un sinistre
- Suivre ses dossiers

### Pour les Administrateurs
- Gérer les clients et leurs informations
- Créer et gérer les devis
- Convertir les devis acceptés en polices
- Gérer les sinistres
- Interface d'administration moderne

---

## 📁 Structure du Projet

```
assurmaghrebia/
├── assurmaghrebia/      # Configuration Django
├── espace_client/       # Module clients, devis, polices
├── sinistre/           # Module sinistres
├── templates/          # Templates HTML
├── static/            # Fichiers statiques (CSS, JS)
├── media/             # Fichiers uploadés
└── db.sqlite3         # Base de données
```

---

## 🔐 Comptes par Défaut

Créez un superuser avec :
```bash
python manage.py createsuperuser
```

---

## 📝 Technologies Utilisées

- **Backend :** Django 5.2.6
- **Base de données :** SQLite
- **Interface Admin :** Jazzmin
- **Formulaires :** Crispy Forms + Bootstrap 4

---

## 🛠️ Commandes Utiles

```bash
# Créer les migrations
python manage.py makemigrations

# Appliquer les migrations
python manage.py migrate

# Créer un superuser
python manage.py createsuperuser

# Collecter les fichiers statiques
python manage.py collectstatic
```

---

## 📞 Support

Pour toute question, consultez la documentation Django : https://docs.djangoproject.com/

---

**Développé avec ❤️ pour AssurMaghrebia**
