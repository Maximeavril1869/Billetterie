"""Paramètres de l'appli : infos du concert, jauge et lecture des secrets."""
import os

VERSION = "1.3.0"  # version de l'appli, affichée en bas des pages

# ---- À modifier ici si besoin -------------------------------------------
CONCERT = {
    "titre": "Concert de la Sainte Cécile",
    "asso": "Association des membres de l'OHL",
    "orchestre": "Association des membres de l'Orchestre l'Harmonie de Lempdes (OHL)",
    "date": "samedi 12 décembre 2026",
    "heure": "17h",
    "portes": "16h",
    "placement": "libre",
    "suppression_donnees": "31 décembre 2026",
    "lieu": "Salle La 2Deuche, Lempdes",
    "adresse": "14 rue Alexandre Vialatte, 63370 Lempdes",
}
CAPACITE = 296            # places standard (296 + 4 PMR = 300 places au total)
CAPACITE_PMR = 4          # places PMR, comprises dans les 300 places au total
MAX_PAR_RESERVATION = 10  # plafond par réservation (places standard + PMR)
MAX_PMR_PAR_RESERVATION = 2  # dont PMR au maximum
UNE_RESA_PAR_EMAIL = True  # une seule réservation active par adresse e-mail
MAX_OBSERVATIONS = 300  # longueur max du champ Observations
TABLE = "Reservations"     # nom de la table Grist
# --------------------------------------------------------------------------


def secret(nom, defaut=None):
    """Lit un secret dans Streamlit (secrets.toml) puis dans l'environnement."""
    try:
        import streamlit as st

        if nom in st.secrets:
            return st.secrets[nom]
    except Exception:
        pass
    return os.environ.get(nom, defaut)
