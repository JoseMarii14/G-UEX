#!/usr/bin/env bash
# ------------------------------------------------------------------
#  G-UEX - Arranca los 3 microservicios en segundo plano
#  Uso:  ./iniciar.sh      (o bien:  bash iniciar.sh)
#  Logs: carpeta logs/     Para pararlos: ./detener.sh
# ------------------------------------------------------------------
set -u
cd "$(dirname "$0")" || exit 1

LOGS="logs"
PIDS=".pids"
TIMEOUT=300   # segundos máximos de espera por servicio (la 1ª vez descarga dependencias)

# Orden de arranque: primero los microservicios REST, después el gateway GraphQL
SERVICIOS="mscontenido:8081 msusuario:8082 msgateway:8080"

puerto_en_uso() {
    (: < "/dev/tcp/127.0.0.1/$1") 2>/dev/null
}

# --- Comprobaciones previas ---
if ! command -v java >/dev/null 2>&1; then
    echo "ERROR: no se encuentra 'java'. Instala un JDK 17 o superior."
    exit 1
fi

for s in $SERVICIOS; do
    puerto=${s##*:}
    if puerto_en_uso "$puerto"; then
        echo "ERROR: el puerto $puerto ya está en uso."
        echo "       ¿Están ya arrancados los servicios? Ejecuta ./detener.sh"
        exit 1
    fi
done

mkdir -p "$LOGS" "$PIDS"

# setsid crea un grupo de procesos propio, así detener.sh puede parar Maven y Java juntos
LANZADOR=""
command -v setsid >/dev/null 2>&1 && LANZADOR="setsid"

# --- Arranque (uno detrás de otro) ---
for s in $SERVICIOS; do
    nombre=${s%%:*}
    puerto=${s##*:}
    log="$LOGS/$nombre.log"

    echo "Arrancando $nombre (puerto $puerto)..."
    ( cd "codigo/$nombre" && exec $LANZADOR nohup sh ./mvnw spring-boot:run ) > "$log" 2>&1 &
    pid=$!
    echo "$pid" > "$PIDS/$nombre.pid"

    segundos=0
    until puerto_en_uso "$puerto"; do
        if ! kill -0 "$pid" 2>/dev/null || grep -qE "BUILD FAILURE|APPLICATION FAILED" "$log"; then
            echo "ERROR: $nombre no ha podido arrancar. Últimas líneas de $log:"
            tail -n 20 "$log"
            exit 1
        fi
        if [ "$segundos" -ge "$TIMEOUT" ]; then
            echo "ERROR: $nombre no ha arrancado en $TIMEOUT s. Revisa $log"
            exit 1
        fi
        sleep 2
        segundos=$((segundos + 2))
    done
    echo "  $nombre listo."
done

echo
echo "Todos los servicios están arrancados:"
echo "  GraphiQL     -> http://localhost:8080/graphiql"
echo "  mscontenido  -> http://localhost:8081/api/videojuegos"
echo "  msusuario    -> http://localhost:8082/api/usuarios"
echo
echo "Logs en directo (Ctrl+C para dejar de verlos, los servicios siguen):"
echo "  tail -f logs/msgateway.log      (o logs/*.log para ver los tres)"
echo
echo "Para detenerlos: ./detener.sh"
