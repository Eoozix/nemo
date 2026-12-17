# Nemo : supervision d'une passerelle levante

Projet du baccalauréat STI2D, spécialité SIN, au lycée de l'Elorn (2024-2025), mené par une équipe de quatre élèves.

**Problème** : faire traverser l'Elorn aux piétons, à Landerneau, sans gêner le passage des bateaux.
**Solution** : une passerelle qui se replie seule à l'arrivée d'un bateau, s'éclaire la nuit et produit une partie de son énergie.

Ce dépôt contient la partie informatique (SIN) : les capteurs, l'enregistrement des données et la page d'administration.

## Fonctionnement

```
Arduino ──(liaison série, 9600 bauds)──> data.py (Flask) ──> base SQLite
                                              │
                                              └──> /data (JSON) ──> page d'administration
```

1. **`arduino.ino`** lit le capteur de présence d'un bateau, la luminosité (pour les lampadaires) et la tension de la batterie, convertie en pourcentage de charge. Il envoie ces mesures sur la liaison série, par exemple `Bateau:…;Lampadaire:…;Tension:…V;Charge:…%;`.
2. **`Data/data.py`** lit la liaison série, enregistre chaque mesure dans la base SQLite, ajoute une ligne au journal quand un état change, et expose la dernière mesure en JSON sur `/data`.
3. **`Data/export_logs.py`** exporte le journal d'un mois dans un fichier texte (exemples dans `Logs/`).
4. **`Html/admin.nemo.panel.html`** affiche l'état de la passerelle à partir de `/data`.

## Lancer le projet

```bash
pip install -r requirements.txt
python Data/data.py
```

Le port série est écrit dans `data.py` (`COM12`) : le remplacer par celui de la carte Arduino.

La page d'administration s'ouvre avec le compte de démonstration `demo` / `demo`. Dans cette version publique, les comptes et les noms de l'équipe ont été retirés du code et des journaux.

## Technologies

Arduino (C++), Python, Flask, Flask-CORS, pySerial, SQLite, HTML et CSS.
