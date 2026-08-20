@echo off

cd /d "C:\Users\vinic\OneDrive\Área de Trabalho\Nova pasta\restaurante"

start "Servidor Restaurante" /min cmd /c "python app.py"

timeout /t 3 /nobreak >nul

start "" "http://127.0.0.1:5000/nova-interface"

exit