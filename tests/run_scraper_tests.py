"""Script pour exécuter tous les tests des scrapers."""

import pytest
import sys
import os
from pathlib import Path

# Ajoute le répertoire racine au path Python
root_dir = Path(__file__).parent.parent
sys.path.insert(0, str(root_dir))

def run_scraper_tests():
    """Exécute tous les tests des scrapers."""
    print("=== Tests des Scrapers JobHunter ===")
    print("Configuration: Metz + Informatique")
    print("Base de données: SQLite dev")
    print()
    
    # Répertoire des tests
    test_dir = Path(__file__).parent / "test_scrapers"
    
    # Options pytest
    pytest_args = [
        str(test_dir),
        "-v",  # Verbose
        "--tb=short",  # Traceback court
        "--color=yes",  # Couleurs
        "-x",  # Arrêter au premier échec
        "--durations=10",  # Afficher les 10 tests les plus lents
    ]
    
    print(f"Exécution des tests dans: {test_dir}")
    print(f"Arguments pytest: {' '.join(pytest_args)}")
    print()
    
    # Exécute les tests
    exit_code = pytest.main(pytest_args)
    
    if exit_code == 0:
        print("\n✅ Tous les tests sont passés avec succès!")
    else:
        print(f"\n❌ Certains tests ont échoué (code de sortie: {exit_code})")
    
    return exit_code

def run_specific_scraper_tests(scraper_name):
    """Exécute les tests d'un scraper spécifique."""
    print(f"=== Tests du scraper {scraper_name.upper()} ===")
    print()
    
    test_file = Path(__file__).parent / "test_scrapers" / f"test_{scraper_name}.py"
    
    if not test_file.exists():
        print(f"❌ Fichier de test non trouvé: {test_file}")
        return 1
    
    pytest_args = [
        str(test_file),
        "-v",
        "--tb=short",
        "--color=yes",
        "-x",
    ]
    
    print(f"Exécution des tests pour: {scraper_name}")
    print()
    
    exit_code = pytest.main(pytest_args)
    
    if exit_code == 0:
        print(f"\n✅ Tests du scraper {scraper_name} réussis!")
    else:
        print(f"\n❌ Tests du scraper {scraper_name} échoués")
    
    return exit_code

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Exécute les tests des scrapers")
    parser.add_argument(
        "--scraper",
        choices=["indeed", "hellowork", "linkedin", "france_travail", "actual", "base", "manager_integration"],
        help="Exécute les tests d'un scraper spécifique"
    )
    
    args = parser.parse_args()
    
    if args.scraper:
        exit_code = run_specific_scraper_tests(args.scraper)
    else:
        exit_code = run_scraper_tests()
    
    sys.exit(exit_code)