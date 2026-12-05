"""
Fragmentos de código del guion de ejercicios.

Los usa generar_guion.py para imprimirlos en el PDF y el script de prueba que los
pega en el proyecto incompleto para comprobar que cada ejercicio compila y funciona.

Cada fragmento indica el fichero ("schema" o "java") y el comentario TODO debajo
del cual hay que pegarlo.
"""

SCHEMA = "codigo/msgateway/src/main/resources/graphql/schema.graphqls"
JAVA = "codigo/msgateway/src/main/java/es/unex/aos/msgateway/controller/GatewayController.java"

FRAGMENTOS = {
    # ------------------------------------------------------------------ Ejercicio 1
    "ej1_usuario": ("schema", "TODO Ejercicio 1: definir el tipo Usuario", """
type Usuario {
    id: ID!
    nombre: String!
    email: String!
    resenas: [Resena]
}
"""),
    "ej1_resena": ("schema", "TODO Ejercicio 1: definir el tipo Resena", """
type Resena {
    id: ID!
    puntuacion: Int!
    comentario: String!
    fecha: String
    videojuego: Videojuego
    usuario: Usuario
}
"""),

    # ------------------------------------------------------------------ Ejercicio 2
    "ej2_schema": ("schema", "TODO Ejercicio 2: consultas de usuarios y reseñas", """
    usuarios: [Usuario]
    usuarioPorId(id: ID!): Usuario
    resenas(videojuegoId: ID, usuarioId: ID): [Resena]
"""),
    "ej2_usuarios": ("java", "TODO Ejercicio 2: consultas de usuarios y reseñas", """
    @QueryMapping
    public List<Usuario> usuarios() {
        return usuarioClient.get()
                .uri("/api/usuarios")
                .retrieve()
                .body(new ParameterizedTypeReference<List<Usuario>>() {});
    }

    @QueryMapping
    public Usuario usuarioPorId(@Argument Long id) {
        return usuarioClient.get()
                .uri("/api/usuarios/{id}", id)
                .retrieve()
                .body(Usuario.class);
    }

    @QueryMapping
    public List<Resena> resenas(@Argument Long videojuegoId, @Argument Long usuarioId) {
        return usuarioClient.get()
                .uri(uri -> uri.path("/api/resenas")
                        .queryParamIfPresent("videojuegoId", Optional.ofNullable(videojuegoId))
                        .queryParamIfPresent("usuarioId", Optional.ofNullable(usuarioId))
                        .build())
                .retrieve()
                .body(new ParameterizedTypeReference<List<Resena>>() {});
    }
"""),

    # ------------------------------------------------------------------ Ejercicio 3
    "ej3_schema": ("schema", "TODO Ejercicio 3: añadir el campo con las reseñas del videojuego", """
    resenas: [Resena]
"""),
    "ej3_java": ("java", "TODO Ejercicio 3: resolvers de campo que unen los dos microservicios", """
    @SchemaMapping(typeName = "Videojuego", field = "resenas")
    public List<Resena> resenasDeVideojuego(Videojuego videojuego) {
        return usuarioClient.get()
                .uri(uri -> uri.path("/api/resenas")
                        .queryParam("videojuegoId", videojuego.id())
                        .build())
                .retrieve()
                .body(new ParameterizedTypeReference<List<Resena>>() {});
    }

    @SchemaMapping(typeName = "Usuario", field = "resenas")
    public List<Resena> resenasDeUsuario(Usuario usuario) {
        return usuarioClient.get()
                .uri(uri -> uri.path("/api/resenas")
                        .queryParam("usuarioId", usuario.id())
                        .build())
                .retrieve()
                .body(new ParameterizedTypeReference<List<Resena>>() {});
    }

    @SchemaMapping(typeName = "Resena", field = "videojuego")
    public Videojuego videojuegoDeResena(Resena resena) {
        return contenidoClient.get()
                .uri("/api/videojuegos/{id}", resena.videojuegoId())
                .retrieve()
                .body(Videojuego.class);
    }
"""),

    # ------------------------------------------------------------------ Ejercicio 4
    "ej4_schema": ("schema", "TODO Ejercicio 4: mutaciones de usuarios y reseñas", """
    crearUsuario(nombre: String!, email: String!): Usuario

    crearResena(
        puntuacion: Int!
        comentario: String!
        videojuegoId: ID!
        usuarioId: ID!
    ): Resena

    actualizarResena(id: ID!, puntuacion: Int!, comentario: String!): Resena

    eliminarResena(id: ID!): Boolean
"""),
    "ej4_crear_usuario": ("java", "TODO Ejercicio 4: mutaciones de usuarios y reseñas", """
    @MutationMapping
    public Usuario crearUsuario(@Argument String nombre, @Argument String email) {
        Map<String, Object> body = Map.of("nombre", nombre, "email", email);

        return usuarioClient.post()
                .uri("/api/usuarios")
                .contentType(MediaType.APPLICATION_JSON)
                .body(body)
                .retrieve()
                .body(Usuario.class);
    }
"""),
    "ej4_crear_resena": ("java", "TODO Ejercicio 4: mutaciones de usuarios y reseñas", """
    @MutationMapping
    public Resena crearResena(
            @Argument Integer puntuacion,
            @Argument String comentario,
            @Argument Long videojuegoId,
            @Argument Long usuarioId) {

        // 1. Validación cruzada: comprobamos en mscontenido que el videojuego exista
        contenidoClient.get()
                .uri("/api/videojuegos/{id}", videojuegoId)
                .retrieve()
                .toBodilessEntity();

        // 2. Si existe, creamos la reseña en msusuario
        Map<String, Object> body = Map.of(
                "puntuacion", puntuacion,
                "comentario", comentario,
                "videojuegoId", videojuegoId,
                "usuarioId", usuarioId
        );

        return usuarioClient.post()
                .uri("/api/resenas")
                .contentType(MediaType.APPLICATION_JSON)
                .body(body)
                .retrieve()
                .body(Resena.class);
    }
"""),
    "ej4_actualizar_eliminar": ("java", "TODO Ejercicio 4: mutaciones de usuarios y reseñas", """
    @MutationMapping
    public Resena actualizarResena(
            @Argument Long id,
            @Argument Integer puntuacion,
            @Argument String comentario) {

        Map<String, Object> body = Map.of(
                "puntuacion", puntuacion,
                "comentario", comentario
        );

        return usuarioClient.put()
                .uri("/api/resenas/{id}", id)
                .contentType(MediaType.APPLICATION_JSON)
                .body(body)
                .retrieve()
                .body(Resena.class);
    }

    @MutationMapping
    public Boolean eliminarResena(@Argument Long id) {
        usuarioClient.delete()
                .uri("/api/resenas/{id}", id)
                .retrieve()
                .toBodilessEntity();
        return true;
    }
"""),

    # ------------------------------------------------------------------ Ejercicio 5
    "ej5_schema": ("schema", "TODO Ejercicio 5: definir el tipo Subscription", """
type Subscription {
    nuevoVideojuego: Videojuego
}
"""),
    "ej5_sink": ("java", "TODO Ejercicio 5: declarar el Sink", """
    // autoCancel = false: el sink sigue vivo aunque se desconecten todos los suscriptores
    private final Sinks.Many<Videojuego> videojuegoSink =
            Sinks.many().multicast().onBackpressureBuffer(Queues.SMALL_BUFFER_SIZE, false);
"""),
    "ej5_emitir": ("java", "TODO Ejercicio 5: emitir el videojuego creado", """
        if (creado != null) {
            videojuegoSink.tryEmitNext(creado);
        }
"""),
    "ej5_suscripcion": ("java", "TODO Ejercicio 5: suscripción nuevoVideojuego", """
    @SubscriptionMapping
    public Flux<Videojuego> nuevoVideojuego() {
        return videojuegoSink.asFlux();
    }
"""),
}

# Orden en que se aplican al probar cada punto de control
POR_EJERCICIO = {
    1: ["ej1_usuario", "ej1_resena"],
    2: ["ej2_schema", "ej2_usuarios"],
    3: ["ej3_schema", "ej3_java"],
    4: ["ej4_schema", "ej4_crear_usuario", "ej4_crear_resena", "ej4_actualizar_eliminar"],
    5: ["ej5_schema", "ej5_sink", "ej5_emitir", "ej5_suscripcion"],
}


def codigo(nombre):
    return FRAGMENTOS[nombre][2].strip("\n")
