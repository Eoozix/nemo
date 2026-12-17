import sqlite3
import time
from datetime import datetime
import os
import serial
import threading
from flask import Flask, jsonify
from flask_cors import CORS
import serial.tools.list_ports

# Initialisation de Flask
app = Flask(__name__)
CORS(app)  # Permet d'accepter les requêtes de n'importe quelle origine

# Chemin vers la base de données
db_path = os.path.join(os.path.dirname(__file__), 'base_de_donnee_nemo.db')

# Fonction pour créer la base de données et ses tables
def create_database():
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Créer la table logs
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        mois TEXT,
        date TEXT,
        action TEXT
    )
    ''')

    # Créer la table capteurs
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS capteurs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT,
        pourcentage_batterie REAL,
        tension_batterie REAL,
        passerelle TEXT,
        bateau TEXT,
        pompe TEXT,
        lampadaires TEXT
    )
    ''')

    conn.commit()
    conn.close()

# Fonction pour ajouter un log dans la base de données
def add_log(mois, date, action):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute('''
    INSERT INTO logs (mois, date, action) VALUES (?, ?, ?)
    ''', (mois, date, action))

    conn.commit()
    conn.close()

# Fonction pour ajouter des données des capteurs dans la base de données
def add_capteur_data(date, pourcentage_batterie, tension_batterie, passerelle, bateau, pompe, lampadaires):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Supprimer les anciennes données des capteurs avant d'ajouter de nouvelles données
    cursor.execute('DELETE FROM capteurs')

    # Ajouter les nouvelles données des capteurs
    cursor.execute('''
    INSERT INTO capteurs (date, pourcentage_batterie, tension_batterie, passerelle, bateau, pompe, lampadaires)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (date, pourcentage_batterie, tension_batterie, passerelle, bateau, pompe, lampadaires))

    conn.commit()
    conn.close()

# Fonction pour exporter les logs dans un fichier texte
def export_logs(mois):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute('SELECT * FROM logs WHERE mois = ?', (mois,))
    logs = cursor.fetchall()

    with open(f'logs_{mois}.txt', 'w') as file:
        for log in logs:
            file.write(f"Date: {log[2]}, Action: {log[3]}\n")

    conn.close()
    print(f"Logs de {mois} exportés avec succès.")

# Configuration du port série
try:
    ser = serial.Serial('COM12', 9600, timeout=1)  # Remplacez 'COM12' par le port correct
    time.sleep(2)  # Pause pour stabiliser la connexion série
    print("🔌 Connexion série établie...")
except serial.SerialException as e:
    print(f"⚠️ Impossible d'ouvrir le port série : {e}")
    ser = None

# Fonction pour collecter les données du port série
def collect_serial_data():
    conn = sqlite3.connect(db_path, check_same_thread=False)
    cursor = conn.cursor()

    print("🔌 Connexion série établie...")
    try:
        while True:
            ligne = ser.readline().decode('utf-8').strip()
            if ligne:
                print(f"🔍 Données reçues : {ligne}")
                # Parsing des données reçues
                try:
                    data_dict = {}
                    elements = ligne.split(';')  # Séparer les champs par ';'
                    for e in elements:
                        if not e.strip():  # Ignorer les éléments vides
                            continue
                        if ':' in e:  # Vérifier que l'élément contient ':'
                            cle, valeur = e.split(':', 1)  # Diviser en clé et valeur
                            data_dict[cle.strip().lower()] = valeur.strip()
                        else:
                            print(f"⚠️ Élément ignoré car mal formaté : {e}")

                    # Récupérer les champs pour la BDD
                    date_now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    pourcentage_batterie = data_dict.get('charge', 'N/A').replace('%', '')  # Supprime le symbole '%'
                    tension_batterie = data_dict.get('tension', 'N/A').replace('V', '')  # Supprime le symbole 'V'
                    passerelle = data_dict.get('passerelle', 'N/A')
                    bateau = data_dict.get('bateau', 'N/A')
                    pompe = data_dict.get('pompe', 'N/A')
                    lampadaire = data_dict.get('lampadaire', 'N/A')

                    # Vérifiez les valeurs avant l'insertion
                    if pourcentage_batterie == 'N/A' or tension_batterie == 'N/A':
                        print("⚠️ Les données pourcentage_batterie ou tension_batterie sont manquantes. Ignorées.")
                        return

                    # Récupérer les anciennes données pour comparaison
                    cursor.execute('SELECT * FROM capteurs ORDER BY id DESC LIMIT 1')
                    last_row = cursor.fetchone()

                    # Supprimer les anciennes lignes et ajouter les nouvelles données dans la BDD
                    cursor.execute('DELETE FROM capteurs')
                    cursor.execute('''
                        INSERT INTO capteurs (date, pourcentage_batterie, tension_batterie, passerelle, bateau, pompe, lampadaires)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    ''', (date_now, pourcentage_batterie, tension_batterie, passerelle, bateau, pompe, lampadaire))
                    conn.commit()

                    # Comparer les anciennes données avec les nouvelles et ajouter des logs si nécessaire
                    if last_row:
                        _, _, old_batterie, old_tension, old_passerelle, old_bateau, old_pompe, old_lampadaire = last_row

                        # Vérification pour le pourcentage de batterie
                        if old_batterie != pourcentage_batterie:
                            add_log(date_now[:7], date_now, f"Pourcentage batterie modifié : {old_batterie}% -> {pourcentage_batterie}%")

                        # Vérification pour la tension de batterie (avec tolérance)
                        tolerance_tension = 1.0  # Tolérance de 1V
                        if old_tension is not None and tension_batterie != 'N/A':
                            try:
                                old_tension = float(old_tension)
                                new_tension = float(tension_batterie)
                                if abs(old_tension - new_tension) > tolerance_tension:
                                    add_log(date_now[:7], date_now, f"Tension batterie modifiée : {old_tension}V -> {new_tension}V")
                            except ValueError:
                                print(f"⚠️ Erreur de conversion pour la tension de batterie : {tension_batterie}")

                        # Vérification pour les autres capteurs
                        if old_passerelle != passerelle:
                            add_log(date_now[:7], date_now, f"Passerelle modifiée : {old_passerelle} -> {passerelle}")
                        if old_bateau != bateau:
                            add_log(date_now[:7], date_now, f"Bateau modifié : {old_bateau} -> {bateau}")
                        if old_pompe != pompe:
                            add_log(date_now[:7], date_now, f"Pompe modifiée : {old_pompe} -> {pompe}")
                        if old_lampadaire != lampadaire:
                            add_log(date_now[:7], date_now, f"Lampadaire modifié : {old_lampadaire} -> {lampadaire}")

                except ValueError as ve:
                    print(f"⚠️ Données mal formatées. Ignorées. Erreur: {ve}")
                    continue

            time.sleep(1)

    except KeyboardInterrupt:
        print("\n⛔ Arrêt demandé par l'utilisateur.")
    finally:
        ser.close()
        conn.close()
        print("🔒 Connexion série et BDD fermées.")

# Route Flask pour récupérer les données
@app.route('/data')
def get_latest_capteur_data():
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Récupérer la dernière entrée
    cursor.execute('SELECT date, pourcentage_batterie, tension_batterie, passerelle, bateau, pompe, lampadaires FROM capteurs ORDER BY id DESC LIMIT 1')
    row = cursor.fetchone()
    conn.close()

    print(f"🔍 Dernière entrée récupérée : {row}")

    if row:
        data = {
            'date': row[0],
            'pourcentage_batterie': row[1],
            'tension_batterie': row[2],
            'passerelle': row[3],
            'bateau': row[4],
            'pompe': row[5],
            'lampadaires': row[6]
        }
    else:
        data = {
            'date': '',
            'pourcentage_batterie': 'N/A',
            'tension_batterie': 'N/A',
            'passerelle': 'Inconnu',
            'bateau': 'Inconnu',
            'pompe': 'Inconnu',
            'lampadaires': 'Inconnu'
        }

    return jsonify(data)

# Lancer les deux processus
if __name__ == '__main__':
    create_database()  # Crée la base de données et les tables si elles n'existent pas

    ports = serial.tools.list_ports.comports()
    print("🔍 Ports disponibles :")
    for port in ports:
        print(f" - {port.device}")

    if ser is not None:
        # Lancer la collecte des données série dans un thread séparé
        serial_thread = threading.Thread(target=collect_serial_data, daemon=True)
        serial_thread.start()
    else:
        print("❌ Impossible de démarrer la collecte des données série. Vérifiez le port série.")

    # Lancer le serveur Flask
    app.run(debug=True)
