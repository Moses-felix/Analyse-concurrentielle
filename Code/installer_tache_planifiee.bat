@echo off
rem ======================================================================
rem  Cree (ou remplace) la tache planifiee Windows qui lance cron_concurrence.bat
rem  chaque jour a 08:00. Les donnees avancent d un jour a chaque execution.
rem
rem  Supprimer : schtasks /Delete /TN "Tableau - Concurrence" /F
rem  Lancer maintenant : schtasks /Run /TN "Tableau - Concurrence"
rem ======================================================================
setlocal
set "TACHE=Tableau - Concurrence"
set "SCRIPT=%~dp0cron_concurrence.bat"
schtasks /Create /TN "%TACHE%" /TR "\"%SCRIPT%\"" /SC DAILY /ST 08:00 /F
if errorlevel 1 (
    echo Echec de la creation de la tache.
) else (
    echo Tache "%TACHE%" creee : tous les jours a 08:00.
    echo Journal : %~dp0log_concurrence.txt
)
pause
