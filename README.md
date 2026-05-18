# Fleet Tracker – WhatsApp Bot

Bot WhatsApp pour le suivi kilométrique bimensuel et la gestion des incidents de flotte.

---

## Fonctionnalités

| Fonctionnalité | Description |
|---|---|
| **Collecte km** | Toutes les 2 semaines, le bot envoie un message à chaque employé pour collecter son kilométrage |
| **Signalement incident** | L'employé envoie un message décrivant son problème ("problème de pneu") |
| **Routage garage** | Si le véhicule est une Ford → email au Garage Ford, sinon → email au garage partenaire |
| **Tableur Google Sheets** | Toutes les données sont sauvegardées : kilométrages, incidents, liste employés |

---

## Stack technique

- **Backend** : Python 3.11 + Flask
- **WhatsApp** : Meta Cloud API
- **Stockage** : Google Sheets (gspread)
- **Email** : Gmail SMTP
- **Scheduler** : APScheduler (toutes les 2 semaines)
- **Hébergement** : Railway.app

---

## Structure Google Sheets

Le tableur doit contenir 3 feuilles (créées automatiquement au premier démarrage) :

### Feuille `Employés`
| Téléphone | Nom | Véhicule habituel |
|---|---|---|
| 33612345678 | Jean Dupont | Ford Transit AB-123-CD |

> Le numéro doit être en format international **sans le `+`** (ex : `33612345678`)

### Feuille `Kilométrages` *(remplie automatiquement)*
Date | Heure | Téléphone | Employé | Véhicule | Kilométrage | Semaine

### Feuille `Incidents` *(remplie automatiquement)*
Date | Téléphone | Employé | Véhicule | Problème | Garage | Statut

---

## Installation & Configuration

### 1. Cloner et installer les dépendances

```bash
cd fleet-tracker
pip install -r requirements.txt
cp .env.example .env
```

### 2. Créer le compte de service Google

1. Aller sur [console.cloud.google.com](https://console.cloud.google.com)
2. Créer un projet → activer **Google Sheets API** et **Google Drive API**
3. Créer un **Compte de service** → télécharger le JSON → le renommer `credentials.json`
4. Placer `credentials.json` à la racine du projet
5. Copier l'email du compte de service (ex : `fleet@monprojet.iam.gserviceaccount.com`)
6. Dans votre Google Sheet → cliquer **Partager** → coller cet email (droits Éditeur)

### 3. Créer le mot de passe d'application Gmail

1. Activer la validation en 2 étapes sur votre compte Google
2. Aller sur [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords)
3. Créer un mot de passe pour "Autre" → copier les 16 caractères
4. Le coller dans `GMAIL_PASSWORD` du fichier `.env`

### 4. Configurer Meta WhatsApp Cloud API

1. Aller sur [developers.facebook.com](https://developers.facebook.com) → créer une app
2. Ajouter le produit **WhatsApp**
3. Dans **Configuration de l'API**, copier :
   - `Access Token` → `WHATSAPP_TOKEN`
   - `Phone number ID` → `WHATSAPP_PHONE_ID`
4. Le webhook sera configuré après le déploiement

### 5. Remplir le fichier `.env`

```env
WHATSAPP_TOKEN=EAAxxxxxx
WHATSAPP_PHONE_ID=123456789
VERIFY_TOKEN=mon_token_secret   # inventez un mot de passe
GOOGLE_SHEET_ID=1BxiMVs0...    # ID dans l'URL du Sheet
GMAIL_USER=votre@gmail.com
GMAIL_PASSWORD=xxxx xxxx xxxx xxxx
GARAGE_FORD_EMAIL=ford@garage.com
GARAGE_OTHER_EMAIL=autre@garage.com
COMPANY_NAME=Mon Entreprise PAC
```

### 6. Déployer sur Railway

```bash
# Installer Railway CLI
npm install -g @railway/cli

railway login
railway init
railway up
```

Récupérer l'URL publique (ex : `https://fleet-tracker.up.railway.app`)

### 7. Configurer le webhook WhatsApp

1. Dans Meta for Developers → votre app → WhatsApp → Configuration
2. **URL de rappel** : `https://fleet-tracker.up.railway.app/webhook`
3. **Token de vérification** : la valeur de `VERIFY_TOKEN` dans votre `.env`
4. Cliquer **Vérifier et enregistrer**
5. S'abonner à l'événement **messages**

---

## Utilisation

### Flux collecte kilométrage (automatique)
```
[Bot]      Bonjour Jean ! C'est la collecte bimensuelle des kilométrages 🚛
           Quel véhicule conduisez-vous en ce moment ?

[Employé]  Ford Transit AB-123-CD

[Bot]      Véhicule enregistré : Ford Transit AB-123-CD ✅
           Combien de kilomètres avez-vous parcourus ces deux dernières semaines ?

[Employé]  1350

[Bot]      ✅ Merci ! J'ai bien enregistré 1350 km pour le véhicule Ford Transit AB-123-CD.
```

### Flux signalement incident (à tout moment)
```
[Employé]  J'ai un problème de pneu

[Bot]      J'ai bien noté votre signalement 🔧
           Sur quel véhicule avez-vous ce problème ?

[Employé]  Ford Transit AB-123-CD

[Bot]      ✅ Signalement transmis au Garage Ford pour le véhicule Ford Transit AB-123-CD.
           Le garage va vous contacter pour fixer un rendez-vous. 🔧
```
→ Un email est automatiquement envoyé au garage concerné.

---

## Déclencher manuellement la collecte km (test)

```bash
curl -X POST https://fleet-tracker.up.railway.app/admin/trigger-km \
  -H "X-Admin-Secret: mon_token_secret"
```
