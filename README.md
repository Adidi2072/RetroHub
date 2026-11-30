# RetroHub Desktop 0.1

Launcher rétro-gaming Windows (Python + PySide6) qui embarque RetroArch.
Consoles : NES, SNES, Nintendo 64, Game Boy Advance. Fonctionne hors ligne.

## Utiliser
1. Récupère `RetroHub-win64` depuis GitHub Actions (onglet *Actions* → *Build RetroHub* → *Run workflow*).
2. Lance `RetroHub.exe`.
3. Bibliothèque → choisis une console → *Ajouter une ROM…* → double-clic pour jouer.

## Lancer depuis les sources (Windows)
```
pip install -r requirements.txt
powershell -ExecutionPolicy Bypass -File scripts/fetch_retroarch.ps1
python main.py
```

## Structure
```
RetroHub/
  main.py               point d'entrée
  interface.py          UI (dashboard, bibliothèque, sauvegardes, manettes)
  emulator_manager.py   consoles, cores, lancement de RetroArch
  settings.py           réglages (config/settings.json)
  RetroArch/            retroarch.exe + cores/
  roms/<console>/       tes ROMs
  saves/                sauvegardes et états (saves/, states/)
  config/  assets/  scripts/  LICENSES/
```

## Licences
Voir `LICENSES/README.txt`. Attention au core **snes9x** (non commercial).
Ne mets pas de ROMs commerciales dans un dépôt public.

## Pas encore dans la 0.1
Pochettes, scan récursif avancé, remap des manettes dans l'UI, thème avec flou réel.
