#!/usr/bin/env bash
# ------------------------------------------------------------------
#  G-UEX - Detiene los 3 microservicios
#  Uso:  ./detener.sh      (o bien:  bash detener.sh)
# ------------------------------------------------------------------
set -u
cd "$(dirname "$0")" || exit 1

PIDS=".pids"
SERVICIOS="msgateway:8080 msusuario:8082 mscontenido:8081"

puerto_en_uso() {
    (: < "/dev/tcp/127.0.0.1/$1") 2>/dev/null
}

pids_en_puerto() {
    if command -v lsof >/dev/null 2>&1; then
        lsof -ti "tcp:$1" -sTCP:LISTEN 2>/dev/null
    elif command -v fuser >/dev/null 2>&1; then
        fuser "$1/tcp" 2>/dev/null
    fi
}

# 1. Parar los procesos arrancados por iniciar.sh (todo su grupo: Maven + Java)
for s in $SERVICIOS; do
    nombre=${s%%:*}
    fichero="$PIDS/$nombre.pid"
    if [ -f "$fichero" ]; then
        pid=$(cat "$fichero")
        if kill -0 "$pid" 2>/dev/null; then
            echo "Deteniendo $nombre..."
            kill -TERM -- "-$pid" 2>/dev/null || kill -TERM "$pid" 2>/dev/null
        fi
        rm -f "$fichero"
    fi
done

# 2. Esperar a que liberen los puertos (apagado ordenado)
for _ in 1 2 3 4 5 6 7 8 9 10; do
    ocupado=0
    for s in $SERVICIOS; do
        puerto_en_uso "${s##*:}" && ocupado=1
    done
    [ "$ocupado" -eq 0 ] && break
    sleep 1
done

# 3. Si algo sigue escuchando en los puertos (p. ej. arrancado desde el IDE), forzar
for s in $SERVICIOS; do
    nombre=${s%%:*}
    puerto=${s##*:}
    if puerto_en_uso "$puerto"; then
        pids=$(pids_en_puerto "$puerto")
        if [ -n "$pids" ]; then
            echo "Forzando la parada de $nombre (puerto $puerto)..."
            kill -9 $pids 2>/dev/null
        else
            echo "AVISO: el puerto $puerto sigue ocupado y no se ha podido identificar el proceso."
        fi
    fi
done

echo "Servicios detenidos."
