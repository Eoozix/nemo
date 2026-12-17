import sqlite3
from datetime import datetime
import os

# Chemin vers la base de données
db_path = os.path.join(os.path.dirname(__file__), 'base_de_donnee_nemo.db')

# Chemin vers le dossier LOGS
logs_path = os.path.join(os.path.dirname(__file__), '..', 'LOGS')

# Fonction pour convertir un mois numérique en lettres
def mois_en_lettres(mois):
    mois_lettres = {
        "01": "janvier", "02": "février", "03": "mars", "04": "avril",
        "05": "mai", "06": "juin", "07": "juillet", "08": "août",
        "09": "septembre", "10": "octobre", "11": "novembre", "12": "décembre"
    }
    return mois_lettres.get(mois, "inconnu")

# Fonction pour exporter les logs
def export_logs(mois):
    # Connexion à la base SQLite
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Sélection des logs pour le mois spécifié
    cursor.execute('SELECT date, action FROM logs WHERE mois = ?', (mois,))
    logs = cursor.fetchall()

    # Vérification si des logs existent pour le mois donné
    if not logs:
        print(f"Aucun log trouvé pour le mois {mois_en_lettres(mois[-2:])}.")
        conn.close()
        return

    # Obtenir l'année actuelle
    year = datetime.now().year
    mois_lettres = mois_en_lettres(mois[-2:])

    # Chemin du fichier exporté
    fichier_logs = os.path.join(logs_path, f'logs_{mois_lettres}_{year}.txt')

    # Exportation des logs dans un fichier texte avec encodage utf-8
    with open(fichier_logs, 'w', encoding='utf-8') as file:
        for log in logs:
            file.write(f"Date: {log[0]}, Action: {log[1]}\n")

    conn.close()
    print(f"Logs de {mois_lettres} {year} exportés avec succès dans {fichier_logs}.")

# Exemple d'utilisation de la fonction
if __name__ == "__main__":
    mois = "2025-04"  # Mois au format "YYYY-MM"

    # Export des logs
    export_logs(mois)