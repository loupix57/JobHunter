#!/bin/bash

# Script de monitoring pour JobHunter
# Optimisé pour Raspberry Pi

set -e

echo "📊 Monitoring de JobHunter..."

# Couleurs pour l'affichage
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Fonction pour afficher le statut
show_status() {
    local service=$1
    local status=$2
    
    if [ "$status" = "active" ]; then
        echo -e "${GREEN}✅ $service: $status${NC}"
    elif [ "$status" = "inactive" ]; then
        echo -e "${RED}❌ $service: $status${NC}"
    else
        echo -e "${YELLOW}⚠️ $service: $status${NC}"
    fi
}

# Vérifier les services système
echo -e "${BLUE}🔧 Services système:${NC}"
show_status "PostgreSQL" "$(systemctl is-active postgresql 2>/dev/null || echo 'inactive')"
show_status "Redis" "$(systemctl is-active redis-server 2>/dev/null || echo 'inactive')"

# Vérifier l'API
echo -e "\n${BLUE}🌐 API JobHunter:${NC}"
if curl -s http://localhost:8000/api/v1/health > /dev/null 2>&1; then
    show_status "API" "active"
    
    # Récupérer les métriques
    echo -e "\n${BLUE}📈 Métriques:${NC}"
    metrics=$(curl -s http://localhost:8000/api/v1/monitoring/metrics 2>/dev/null || echo '{}')
    
    if [ "$metrics" != "{}" ]; then
        echo "$metrics" | python3 -c "
import json, sys
try:
    data = json.load(sys.stdin)
    db = data.get('database', {})
    system = data.get('system', {})
    
    print(f'📊 Offres totales: {db.get(\"total_offers\", \"N/A\")}')
    print(f'📊 Offres actives: {db.get(\"active_offers\", \"N/A\")}')
    print(f'📊 Doublons: {db.get(\"duplicates\", \"N/A\")}')
    print(f'📊 Offres récentes (24h): {db.get(\"recent_offers\", \"N/A\")}')
    print(f'💻 CPU: {system.get(\"cpu_percent\", \"N/A\")}%')
    print(f'🧠 Mémoire: {system.get(\"memory_percent\", \"N/A\")}%')
    print(f'💾 Disque: {system.get(\"disk_percent\", \"N/A\")}%')
except:
    print('❌ Impossible de récupérer les métriques')
"
    fi
else
    show_status "API" "inactive"
fi

# Vérifier les logs d'erreur
echo -e "\n${BLUE}📋 Dernières erreurs:${NC}"
if [ -f "logs/errors.log" ]; then
    error_count=$(tail -n 100 logs/errors.log | wc -l)
    if [ "$error_count" -gt 0 ]; then
        echo -e "${RED}❌ $error_count erreurs dans les logs${NC}"
        echo "Dernières erreurs:"
        tail -n 5 logs/errors.log | sed 's/^/  /'
    else
        echo -e "${GREEN}✅ Aucune erreur récente${NC}"
    fi
else
    echo -e "${YELLOW}⚠️ Fichier de logs d'erreur non trouvé${NC}"
fi

# Vérifier l'espace disque
echo -e "\n${BLUE}💾 Espace disque:${NC}"
df -h / | tail -n 1 | awk '{
    used = $5
    gsub(/%/, "", used)
    if (used > 90) {
        print "🔴 Espace disque critique: " $5 " utilisé"
    } else if (used > 80) {
        print "🟡 Espace disque: " $5 " utilisé"
    } else {
        print "🟢 Espace disque: " $5 " utilisé"
    }
}'

# Vérifier la température du RPi (si disponible)
if [ -f "/sys/class/thermal/thermal_zone0/temp" ]; then
    temp=$(cat /sys/class/thermal/thermal_zone0/temp)
    temp_c=$((temp / 1000))
    echo -e "\n${BLUE}🌡️ Température CPU: ${temp_c}°C${NC}"
    
    if [ "$temp_c" -gt 80 ]; then
        echo -e "${RED}🔴 Température élevée!${NC}"
    elif [ "$temp_c" -gt 70 ]; then
        echo -e "${YELLOW}🟡 Température modérée${NC}"
    else
        echo -e "${GREEN}🟢 Température normale${NC}"
    fi
fi

# Vérifier les processus JobHunter
echo -e "\n${BLUE}🔄 Processus JobHunter:${NC}"
jobhunter_processes=$(ps aux | grep -E "(uvicorn|celery)" | grep -v grep | wc -l)
if [ "$jobhunter_processes" -gt 0 ]; then
    echo -e "${GREEN}✅ $jobhunter_processes processus JobHunter actifs${NC}"
    ps aux | grep -E "(uvicorn|celery)" | grep -v grep | sed 's/^/  /'
else
    echo -e "${RED}❌ Aucun processus JobHunter actif${NC}"
fi

# Suggestions
echo -e "\n${BLUE}💡 Suggestions:${NC}"
if ! curl -s http://localhost:8000/api/v1/health > /dev/null 2>&1; then
    echo "  - Démarrer l'API avec: ./scripts/start.sh"
fi

if [ ! -f "logs/errors.log" ] || [ "$(tail -n 100 logs/errors.log | wc -l)" -eq 0 ]; then
    echo "  - Vérifier les logs avec: tail -f logs/jobhunter.log"
fi

echo -e "\n${GREEN}🎯 Monitoring terminé!${NC}"