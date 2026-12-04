@echo off
rem ------------------------------------------------------------------
rem  G-UEX - Detiene los 3 microservicios (Windows)
rem  Uso:  doble clic en detener.bat, o desde una consola: detener.bat
rem
rem  Solo se paran procesos java.exe que escuchen en los puertos de los
rem  servicios, asi que nunca se cierra el IDE ni otros programas.
rem  Las ventanas abiertas por iniciar.bat se cierran solas al pararse.
rem ------------------------------------------------------------------
setlocal
cd /d "%~dp0"

rem Avisar a las ventanas de iniciar.bat de que es una parada normal, no un fallo
if not exist .pids mkdir .pids
type nul > .pids\detenido

rem Parar los procesos java.exe que escuchen en los puertos de los servicios
for %%p in (8080 8082 8081) do (
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr /r /c:":%%p .*LISTENING"') do (
        tasklist /FI "PID eq %%a" /FI "IMAGENAME eq java.exe" /NH | findstr /i "java.exe" >nul
        if not errorlevel 1 (
            echo Deteniendo el servicio del puerto %%p - PID %%a...
            taskkill /PID %%a /F >nul 2>&1
        ) else (
            rem Si el PID ya no existe es que lo acabamos de parar - netstat lo lista por IPv4 e IPv6
            tasklist /FI "PID eq %%a" /NH | findstr /c:" %%a " >nul
            if not errorlevel 1 echo AVISO: el puerto %%p lo usa un proceso que no es Java - PID %%a. No se toca.
        )
    )
)

echo Servicios detenidos.
echo.
pause
