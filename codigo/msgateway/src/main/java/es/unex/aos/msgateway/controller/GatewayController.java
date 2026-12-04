package es.unex.aos.msgateway.controller;

import es.unex.aos.msgateway.dto.*;
import org.springframework.core.ParameterizedTypeReference;
import org.springframework.graphql.data.method.annotation.*;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Controller;
import org.springframework.web.client.RestClient;
import reactor.core.publisher.Flux;
import reactor.core.publisher.Sinks;
import reactor.util.concurrent.Queues;

import java.util.List;
import java.util.Map;
import java.util.Optional;

@Controller
public class GatewayController {

    private final RestClient contenidoClient = RestClient.create("http://localhost:8081");
    private final RestClient usuarioClient = RestClient.create("http://localhost:8082");
    // autoCancel = false: el sink sigue vivo aunque se desconecten todos los suscriptores
    private final Sinks.Many<Videojuego> videojuegoSink =
            Sinks.many().multicast().onBackpressureBuffer(Queues.SMALL_BUFFER_SIZE, false);

    // --- QUERIES ---

    @QueryMapping
    public List<Videojuego> videojuegos(
            @Argument String titulo,
            @Argument String genero,
            @Argument String desarrollador,
            @Argument String plataforma) {
        return contenidoClient.get()
                .uri(uri -> uri.path("/api/videojuegos")
                        .queryParamIfPresent("titulo", Optional.ofNullable(titulo))
                        .queryParamIfPresent("genero", Optional.ofNullable(genero))
                        .queryParamIfPresent("desarrollador", Optional.ofNullable(desarrollador))
                        .queryParamIfPresent("plataforma", Optional.ofNullable(plataforma))
                        .build())
                .retrieve()
                .body(new ParameterizedTypeReference<List<Videojuego>>() {});
    }

    @QueryMapping
    public Videojuego videojuegoPorId(@Argument Long id) {
        return contenidoClient.get()
                .uri("/api/videojuegos/{id}", id)
                .retrieve()
                .body(Videojuego.class);
    }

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

    @QueryMapping
    public List<Desarrollador> desarrolladores() {
        return contenidoClient.get()
                .uri("/api/desarrolladores")
                .retrieve()
                .body(new ParameterizedTypeReference<List<Desarrollador>>() {});
    }

    @QueryMapping
    public List<Genero> generos() {
        return contenidoClient.get()
                .uri("/api/generos")
                .retrieve()
                .body(new ParameterizedTypeReference<List<Genero>>() {});
    }

    @QueryMapping
    public List<Plataforma> plataformas() {
        return contenidoClient.get()
                .uri("/api/plataformas")
                .retrieve()
                .body(new ParameterizedTypeReference<List<Plataforma>>() {});
    }

    // --- RELACIONES CRUZADAS ENTRE MICROSERVICIOS (@SchemaMapping) ---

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

    // --- MUTATIONS ---

    @MutationMapping
    public Videojuego crearVideojuego(
            @Argument String titulo,
            @Argument Integer anioLanzamiento,
            @Argument Long desarrolladorId,
            @Argument Long generoId,
            @Argument List<Long> plataformaIds) {

        Map<String, Object> body = Map.of(
                "titulo", titulo,
                "anioLanzamiento", anioLanzamiento,
                "desarrolladorId", desarrolladorId,
                "generoId", generoId,
                "plataformaIds", plataformaIds
        );

        Videojuego creado = contenidoClient.post()
                .uri("/api/videojuegos")
                .contentType(MediaType.APPLICATION_JSON)
                .body(body)
                .retrieve()
                .body(Videojuego.class);
        if (creado != null) {
            videojuegoSink.tryEmitNext(creado);
        }
        return creado;
    }

    @MutationMapping
    public Videojuego actualizarVideojuego(
            @Argument Long id,
            @Argument String titulo,
            @Argument Integer anioLanzamiento,
            @Argument Long desarrolladorId,
            @Argument Long generoId,
            @Argument List<Long> plataformaIds) {

        Map<String, Object> body = Map.of(
                "titulo", titulo,
                "anioLanzamiento", anioLanzamiento,
                "desarrolladorId", desarrolladorId,
                "generoId", generoId,
                "plataformaIds", plataformaIds
        );

        return contenidoClient.put()
                .uri("/api/videojuegos/{id}", id)
                .contentType(MediaType.APPLICATION_JSON)
                .body(body)
                .retrieve()
                .body(Videojuego.class);
    }

    @MutationMapping
    public Boolean eliminarVideojuego(@Argument Long id) {
        // 1. Borramos el videojuego en mscontenido (si no existe, lanza 404 y no seguimos)
        contenidoClient.delete()
                .uri("/api/videojuegos/{id}", id)
                .retrieve()
                .toBodilessEntity();

        // 2. Borramos sus reseñas en msusuario para no dejar reseñas huérfanas
        usuarioClient.delete()
                .uri(uri -> uri.path("/api/resenas").queryParam("videojuegoId", id).build())
                .retrieve()
                .toBodilessEntity();
        return true;
    }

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

    @MutationMapping
    public Usuario actualizarUsuario(@Argument Long id, @Argument String nombre, @Argument String email) {
        Map<String, Object> body = Map.of("nombre", nombre, "email", email);

        return usuarioClient.put()
                .uri("/api/usuarios/{id}", id)
                .contentType(MediaType.APPLICATION_JSON)
                .body(body)
                .retrieve()
                .body(Usuario.class);
    }

    @MutationMapping
    public Boolean eliminarUsuario(@Argument Long id) {
        // msusuario borra también las reseñas del usuario
        usuarioClient.delete()
                .uri("/api/usuarios/{id}", id)
                .retrieve()
                .toBodilessEntity();
        return true;
    }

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

    @MutationMapping
    public Resena actualizarResena(@Argument Long id, @Argument Integer puntuacion, @Argument String comentario) {
        Map<String, Object> body = Map.of("puntuacion", puntuacion, "comentario", comentario);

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

    // --- SUBSCRIPTIONS ---

    @SubscriptionMapping
    public Flux<Videojuego> nuevoVideojuego() {
        return videojuegoSink.asFlux();
    }
}