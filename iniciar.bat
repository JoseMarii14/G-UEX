@echo off
rem ------------------------------------------------------------------
rem  G-UEX - Arranca los 3 microservicios (Windows)
rem  Uso:  doble clic en iniciar.bat, o desde una consola: iniciar.bat
rem  Cada servicio se abre en su propia ventana, donde se ven sus logs.
rem  Para pararlos: detener.bat (o cerrar las ventanas)
rem ------------------------------------------------------------------
setlocal EnableDelayedExpansion
cd /d "%~dp0"

rem Segundos maximos de espera por servicio (la 1a vez descarga dependencias)
set TIMEOUT_SEG=300

rem --- Comprobaciones previas ---
where java >nul 2>&1
if errorlevel 1 (
    echo ERROR: no se encuentra 'java'. Instala un JDK 17 o superior.
    goto :error
)

for %%p in (8081 8082 8080) do (
    netstat -ano | findstr /r /c:":%%p .*LISTENING" >nul
    if not errorlevel 1 (
        echo ERROR: el puerto %%p ya esta en uso.
        echo        Estan ya arrancados los servicios? Ejecuta detener.bat
        goto :error
    )
)

if not exist .pids mkdir .pids
rem Marca que deja detener.bat para que las ventanas se cierren solas
if exist .pids\detenido del .pids\detenido

rem --- Arranque en orden: primero los REST, despues el gateway GraphQL ---
call :arrancar mscontenido 8081 || goto :error
call :arrancar msusuario   8082 || goto :error
call :arrancar msgateway   8080 || goto :error

echo.
echo Todos los servicios estan arrancados:
echo   GraphiQL     -^> http://localhost:8080/graphiql
echo   mscontenido  -^> http://localhost:8081/api/videojuegos
echo   msusuario    -^> http://localhost:8082/api/usuarios
echo.
echo Para detenerlos: detener.bat
echo.
pause
exit /b 0

:error
echo.
pause
exit /b 1

rem ------------------------------------------------------------------
rem  :arrancar <servicio> <puerto>
rem ------------------------------------------------------------------
:arrancar
set NOMBRE=%1
set PUERTO=%2
rem Si Maven falla, la ventana crea este fichero y se queda abierta mostrando el error.
rem Si lo ha parado detener.bat (existe .pids\detenido), la ventana se cierra sola.
set FALLO=.pids\fallo_%NOMBRE%
echo Arrancando %NOMBRE% (puerto %PUERTO%)...
if exist "%FALLO%" del "%FALLO%"

start "G-UEX: %NOMBRE%" cmd /c "cd /d codigo\%NOMBRE% && .\mvnw.cmd spring-boot:run || (if not exist ..\..\.pids\detenido (type nul > ..\..\%FALLO% & echo. & echo *** %NOMBRE% ha fallado: revisa el error de arriba *** & pause))"

set /a SEG=0
:esperar
netstat -ano | findstr /r /c:":%PUERTO% .*LISTENING" >nul
if not errorlevel 1 (
    echo   %NOMBRE% listo.
    exit /b 0
)
if exist "%FALLO%" (
    echo ERROR: %NOMBRE% no ha podido arrancar. Mira el error en su ventana.
    exit /b 1
)
if !SEG! geq %TIMEOUT_SEG% (
    echo ERROR: %NOMBRE% no ha arrancado en %TIMEOUT_SEG% s. Mira su ventana.
    exit /b 1
)
rem Espera de 2 segundos
ping -n 3 127.0.0.1 >nul
set /a SEG+=2
goto :esperar
