# Scripts JobHunter

Ce dossier contient tous les scripts d'installation et de démarrage pour JobHunter.

## 🐳 Scripts Docker

### Build
- `docker-build.sh` - Build ARM64 pour Raspberry Pi
- `docker-build-x86.sh` - Build x86_64 pour PC/Mac  
- `docker-build.bat` - Build Windows

### Démarrage
- `docker-start.sh` - Démarrage ARM64 pour Raspberry Pi
- `docker-start.bat` - Démarrage Windows

## 🐍 Scripts Conda

### Installation
- `install-conda.sh` - Installation Linux/Mac
- `install-conda.bat` - Installation Windows

### Démarrage
- `start-conda.sh` - Démarrage Linux/Mac
- `start-conda.bat` - Démarrage Windows

## 🔧 Scripts Utilitaires

- `monitor.sh` - Monitoring de l'application

## 🚀 Utilisation

### Docker (Recommandé)
```bash
# Raspberry Pi
./docker-build.sh
./docker-start.sh

# PC/Mac
./docker-build-x86.sh
./docker-start.sh
```

### Conda (Développement)
```bash
# Linux/Mac
./install-conda.sh
./start-conda.sh

# Windows
install-conda.bat
start-conda.bat
```

## 📋 Prérequis

### Docker
- Docker installé
- docker-compose installé

### Conda
- Miniconda ou Anaconda installé
- Python 3.9+