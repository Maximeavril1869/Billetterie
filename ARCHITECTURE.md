# Architecture

```
Visiteur ──► app.py (Streamlit) ──► core/service.py (règles métier)
                                      ├─► core/store.py   ──► API Grist (table « Reservations »)
                                      └─► core/mailer.py  ──► Gmail (SMTP SSL, mot de passe d'application)
```

| Fichier | Rôle |
|---|---|
| `app.py` | Pages : publique (compteur + formulaire), annulation (`?annuler=<token>`), admin (`?admin=1`) |
| `core/settings.py` | Infos du concert, jauge, plafond, lecture des secrets |
| `core/service.py` | Jauge, liste d'attente (FIFO), annulation, promotion, validations |
| `core/store.py` | Lecture/écriture Grist par API REST, création de la table |
| `core/mailer.py` | Envoi Gmail et modèles de messages |
| `setup_grist.py` | Crée la table dans Grist (une fois) |
| `tests/` | Tests pytest avec un faux Grist en mémoire |

## Table Grist « Reservations »

`Prenom`, `Nom`, `Email`, `Telephone`, `Places` (places standard), `PMR` (places PMR), `Observations` (texte libre facultatif, 300 caractères max), `Statut` (`confirmee` / `attente` / `annulee`),
`Token` (secret du lien d'annulation), `DateCommande` (date et heure de la commande, à titre d'info). L'ordre d'arrivée est le numéro de ligne Grist.

## Règles

- Deux jauges : 296 places standard et 4 places PMR (300 au total). Réservation confirmée si les deux jauges
  suffisent, sinon liste d'attente (une même liste, promotion dans l'ordre d'arrivée, strict par catégorie : voir plus bas).
- Plafond par réservation : 10 places (PMR comprises), dont 2 PMR au plus.
- Téléphone obligatoire (9 à 15 chiffres) : l'asso rappelle toute personne ayant saisi une observation. L'observation est rappelée dans les mails de confirmation, d'attente, de promotion et de modification.
- Infos affichées en en-tête et dans les mails : ouverture des portes à 16h, placement libre (valeurs dans `core/settings.py`, dictionnaire `CONCERT`).
- Au démarrage, l'appli ajoute les colonnes manquantes à la table Grist (`assurer_colonnes`).
- Logo : `assets/logo.svg` inséré en SVG en ligne à côté du titre ; « OHL » utilise `currentColor`, donc suit le thème clair/sombre (`logo-blanc.svg` n'est plus utilisé).
- Le service (`creer_service`) est mis en cache avec la date de modification du code comme clé, pour qu'un redéploiement ne garde pas un ancien objet.
- Écriture tolérante : si une colonne manque dans Grist, l'appli réessaie sans elle au lieu d'échouer.
- Annulation partielle : le lien d'annulation permet de retirer seulement certaines places ; l'id (rang d'arrivée) est conservé, les places libérées font monter la liste d'attente.
- Un verrou protège les réservations simultanées dans l'appli ; un contrôle après écriture
  rétrograde la plus récente en attente si deux processus ont débordé la jauge.
- Annulation : statut `annulee`, puis promotion de la liste d'attente dans l'ordre d'arrivée
  Ordre strict par catégorie (standard / PMR) : une demande en attente qui ne rentre pas bloque, dans chaque catégorie
  qu'elle touche, toutes les demandes arrivées après elle (aucune n'est promue ni confirmée « en passant devant »).
  Une demande n'est jamais confirmée partiellement. Une nouvelle réservation va aussi en attente si une demande
  en attente existe déjà dans la même catégorie, même s'il reste des places. Les mails de liste d'attente sont
  envoyés à l'inscription (`message_attente`) et à la promotion (`message_promotion`).
- Rang en liste d'attente (`rang_attente`) : affiché dans le mail d'inscription en attente (rang du moment) et sur la page du lien (rang à jour) ; aucun mail quand il change.
- Compteur public : total « X places restantes sur 300 » (standard + PMR) puis ligne PMR ;  « Complet » (standard) / « Places PMR : complet » dès que la catégorie est pleine OU qu'une demande y attend (`Etat.file_std`, `file_pmr`) ; la page admin garde le compteur réel.
- Annuler à la main dans Grist ne prévient personne : utiliser le bouton « Promouvoir la liste d'attente » de la page admin.
- Si l'envoi du mail échoue, la réservation reste enregistrée et le visiteur est prévenu.
- Les noms et e-mails ne sont jamais affichés publiquement.
- Visiteurs : menu/barre Streamlit masqués (`.streamlit/config.toml` `toolbarMode="minimal"` + CSS) ; les erreurs techniques vont dans les logs, pas à l'écran.

- Mention de protection des données sous le formulaire (`mention_donnees()` dans `app.py`) : contact = adresse `GMAIL_USER`, suppression au 31/12/2026 (`settings.py`).
- Mails de réservation confirmée : mention du bracelet remis à l'entrée (`BRACELET` dans `core/mailer.py`).
- Formulaire : une seule légende regroupe plafond, règle « un enfant = une place » et bracelet, pour ne pas multiplier les blocs d'information.
- Mails : adresse de la salle (`CONCERT["adresse"]`) + lien Google Maps généré par `_lien_plan()` dans `core/mailer.py`.
- Admin : `renvoyer_nouveau_lien()` (service) + `message_nouveau_lien()` (mailer) renvoient un mail aux réservations actives ; protégé par une case à cocher et un verrou de session.
- En-tête : logo OHL à gauche, texte au centre, logo de la Ville de Lempdes (120 px de haut, `assets/logo-lempdes.png`, PNG transparent avec liseré blanc (lisible en thème clair et sombre), inséré en base64 par `_logo_ville_html()` dans `app.py`) à droite.
- Lignes saisies à la main dans Grist : statut lu de façon tolérante (`_statut()` dans `core/store.py` : accents/majuscules ignorés, statut vide + places = confirmée), nombre de places lu par `_entier()`.
- Version de l'appli : `VERSION` dans `core/settings.py`, affichée en bas de chaque page.
