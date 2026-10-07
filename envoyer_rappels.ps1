# envoyer_rappels.ps1
# Script d'envoi automatique des rappels avec logging

$ErrorActionPreference = "Stop"

# Aller dans le dossier du projet
Set-Location "C:\Users\MEDIA PC\e_learning_chatbot"

# Activer l'environnement virtuel
& ".\venv\Scripts\Activate.ps1"

# Exécuter la commande et logguer
$date = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
Write-Output "[$date] Début de l'envoi des rappels" >> logs\rappels.log
python manage.py envoyer_rappels 2>&1 >> logs\rappels.log
Write-Output "[$date] Fin de l'envoi des rappels" >> logs\rappels.log
Write-Output "----------------------------------------" >> logs\rappels.log