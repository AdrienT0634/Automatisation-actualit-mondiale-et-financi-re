# La Matinale Éco & Monde — E-mail 8 min + Podcast YouTube Music

Pipeline automatisé quotidien qui génère chaque matin :
1. **Un e-mail de ~8 minutes de lecture** (~1 800 mots) résumant :
   - Les actualités **mondiales** de la veille
   - Les actualités en **France** de la veille
   - L'**actualité boursière** (tendance à la hausse ou à la baisse des grands indices)
   - Les **principaux indicateurs** d'évolution probable des marchés (Fed, BCE, taux 10 ans, inflation, pétrole, or, EUR/USD, VIX, calendrier macro)
2. **Un podcast audio en français (~8 min)** à deux voix neurales (`Claire` et `Thomas`), publié automatiquement sur un **flux RSS compatible YouTube Music** (et exportable en vidéo `.mp4` 1080p si besoin).

---

## Comment écouter le podcast automatiquement sur YouTube Music

YouTube Music intègre nativement les podcasts via **flux RSS** dans YouTube Studio : une fois configuré une seule fois, chaque nouvel épisode généré le matin apparaît automatiquement dans votre bibliothèque YouTube Music.

### Mise en service en 5 minutes (100 % gratuit via GitHub Actions + GitHub Pages)

1. **Créer un dépôt GitHub** (public pour GitHub Pages gratuit, afin que YouTube Studio puisse lire le flux RSS) et y pousser ce dossier `matinale-podcast/`.
2. **Activer GitHub Pages** : *Settings → Pages → Deploy from a branch → `main` / `/docs`*.
   Votre flux RSS sera accessible à :
   `https://<votre-pseudo>.github.io/<votre-repo>/feed.xml`
3. **Ajouter les secrets & variables dans GitHub** (*Settings → Secrets and variables → Actions*) :
   - **Secrets** :
     - `GEMINI_API_KEY` : clé API Google AI Studio (`aistudio.google.com`)
     - `GMAIL_SENDER` : votre adresse Gmail d'envoi
     - `RECIPIENT_EMAIL` : votre adresse Gmail de réception
     - `GMAIL_APP_PASSWORD` : mot de passe d'application Google (Compte Google → Sécurité → Validation en 2 étapes → Mots de passe d'application)
   - **Variables** :
     - `PODCAST_BASE_URL` : `https://adrient0634.github.io/Automatisation-actualit-mondiale-et-financi-re`
     - `YOUTUBE_MUSIC_PODCAST_URL` *(optionnel)* : lien de votre podcast sur YouTube Music une fois créé
4. **Lancer une première fois le workflow** (*Actions → La Matinale Éco & Monde → Run workflow*) pour publier le premier épisode et générer `docs/feed.xml`.
5. **Connecter le flux à YouTube Music (une seule fois)** :
   - **Option 1 (100 % privé dans l'appli YouTube Music) :** *Bibliothèque → Podcasts → + Ajouter un podcast → Ajouter un flux RSS* → collez `https://adrient0634.github.io/Automatisation-actualit-mondiale-et-financi-re/feed.xml`.
   - **Option 2 (via YouTube Studio) :** *YouTube Studio → Créer → Nouveau podcast → Envoyer un flux RSS* → collez l'URL du flux et validez le code reçu par e-mail.
   - Chaque matin à 06h30 (hiver) / 07h30 (été), GitHub Actions génère le briefing, envoie l'e-mail, génère le MP3 et met à jour `feed.xml` pour YouTube Music.

## Utilisation locale

```bash
pip install -r requirements.txt
python scripts/make_cover.py
export GEMINI_API_KEY="..."
export GMAIL_APP_PASSWORD="..."
export RECIPIENT_EMAIL="votre.email@gmail.com"
export PODCAST_BASE_URL="https://adrient0634.github.io/Automatisation-actualit-mondiale-et-financi-re"
python src/main.py --export-mp4
```
