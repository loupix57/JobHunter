# Configuration Conda pour JobHunter

## Vue d'ensemble

Ce guide explique comment configurer et utiliser l'environnement conda pour JobHunter, optimisé pour Raspberry Pi.

## Prérequis

### Installation de Conda

#### Option 1: Miniconda (recommandé)
```bash
# Télécharger Miniconda pour Linux ARM64
wget https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-aarch64.sh

# Installer
bash Miniconda3-latest-Linux-aarch64.sh

# Recharger le shell
source ~/.bashrc
```

#### Option 2: Anaconda
```bash
# Télécharger Anaconda pour Linux ARM64
wget https://repo.anaconda.com/archive/Anaconda3-2023.09-0-Linux-aarch64.sh

# Installer
bash Anaconda3-2023.09-0-Linux-aarch64.sh

# Recharger le shell
source ~/.bashrc
```

## Installation rapide

### 1. Installation automatique
```bash
# Cloner le projet
git clone <repository_url>
cd jobhunter

# Installation complète avec conda
./scripts/conda_install.sh
```

### 2. Configuration manuelle
```bash
# Créer l'environnement
conda env create -f environment.yml

# Activer l'environnement
conda activate jobhunter

# Configuration
cp env.example .env
# Éditer .env avec vos paramètres
```

## Utilisation

### Démarrage
```bash
# Activer l'environnement
conda activate jobhunter

# Démarrer l'application
./scripts/conda_start.sh
```

### Développement
```bash
# Activer l'environnement
conda activate jobhunter

# Installer des packages supplémentaires
conda install package_name
# ou
pip install package_name

# Mettre à jour l'environnement
conda env update -f environment.yml
```

## Gestion de l'environnement

### Commandes utiles
```bash
# Lister les environnements
conda env list

# Activer l'environnement
conda activate jobhunter

# Désactiver l'environnement
conda deactivate

# Supprimer l'environnement
conda env remove -n jobhunter

# Exporter l'environnement
conda env export > environment_backup.yml
```

### Mise à jour
```bash
# Mettre à jour conda
conda update conda

# Mettre à jour l'environnement
conda env update -f environment.yml

# Mettre à jour un package spécifique
conda update package_name
```

## Configuration avancée

### Variables d'environnement
```bash
# Ajouter des variables à l'environnement conda
conda env config vars set DATABASE_URL=postgresql://user:pass@localhost/db
conda env config vars set REDIS_URL=redis://localhost:6379

# Voir les variables
conda env config vars list

# Supprimer une variable
conda env config vars unset VARIABLE_NAME
```

### Channels personnalisés
```bash
# Ajouter un channel
conda config --add channels channel_name

# Voir les channels
conda config --show channels
```

## Dépannage

### Problèmes courants

1. **Environnement non trouvé**
   ```bash
   # Vérifier que l'environnement existe
   conda env list
   
   # Recréer l'environnement
   conda env remove -n jobhunter
   conda env create -f environment.yml
   ```

2. **Packages manquants**
   ```bash
   # Réinstaller les packages
   conda env update -f environment.yml
   
   # Ou installer manuellement
   pip install -r requirements.txt
   ```

3. **Conflits de versions**
   ```bash
   # Voir les conflits
   conda list --show-channel-urls
   
   # Résoudre les conflits
   conda update --all
   ```

### Logs de debug
```bash
# Activer les logs détaillés
conda config --set verbosity 3

# Voir les logs d'installation
conda env create -f environment.yml --verbose
```

## Optimisations Raspberry Pi

### Configuration mémoire
```bash
# Limiter l'utilisation mémoire
conda config --set solver libmamba
conda config --set channel_priority strict
```

### Cache
```bash
# Nettoyer le cache
conda clean --all

# Voir l'espace utilisé
conda info
```

### Performance
```bash
# Utiliser mamba pour des installations plus rapides
conda install mamba -c conda-forge
mamba env create -f environment.yml
```

## Intégration avec l'IDE

### VS Code
```json
// .vscode/settings.json
{
    "python.defaultInterpreterPath": "~/miniconda3/envs/jobhunter/bin/python",
    "python.terminal.activateEnvironment": true
}
```

### PyCharm
1. File > Settings > Project > Python Interpreter
2. Add Interpreter > Conda Environment
3. Sélectionner l'environnement `jobhunter`

## Sauvegarde et restauration

### Sauvegarde
```bash
# Exporter l'environnement
conda env export > environment_backup.yml

# Sauvegarder les packages pip
pip freeze > requirements_backup.txt
```

### Restauration
```bash
# Restaurer l'environnement
conda env create -f environment_backup.yml

# Restaurer les packages pip
pip install -r requirements_backup.txt
```

## Bonnes pratiques

### Développement
- Toujours activer l'environnement avant de travailler
- Utiliser des environnements séparés pour différents projets
- Documenter les changements dans environment.yml

### Production
- Utiliser des versions fixes des packages
- Tester l'environnement avant le déploiement
- Sauvegarder régulièrement la configuration

### Maintenance
- Mettre à jour régulièrement conda
- Nettoyer le cache périodiquement
- Surveiller l'espace disque utilisé