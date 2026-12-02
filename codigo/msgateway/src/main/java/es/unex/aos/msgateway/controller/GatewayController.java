package es.unex.aos.msgateway.controller;

import es.unex.aos.msgateway.dto.*;
import org.springframework.core.ParameterizedTypeReference;
import org.springframework.graphql.data.method.annotation.*;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Controller;
import org.springframework.web.client.RestClient;
import reactor.core.publisher.Flux;
import reactor.core.publisher.Sinks;

import java.util.List;
import java.util.Map;
import java.util.Optional;

@Controller
public class GatewayController {

    private final RestClient contenidoClient = RestClient.create("http://localhost:8081");
    private final RestClient usuarioClient = RestClient.create("http://localhost:8082");
    private final Sinks.Many<Videojuego> videojuegoSink = Sinks.many().multicast().onBackpressureBuffer();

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
    public List<Resena> resenas(@Argument Long videojuegoId, @Argument Long usuarioId) {
        return usuarioClient.get()
                .uri(uri -> uri.path("/api/resenas")
                        .queryParamIfPresent("videojuegoId", Optional.ofNullable(videojuegoId))
                        .queryParamIfPresent("usuarioId", Optional.ofNullable(usuarioId))
                        .build())
                .retrieve()
                .body(new ParameterizedTypeReference<List<Resena>>() {});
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

    // --- SUBSCRIPTIONS ---

    @SubscriptionMapping
    public Flux<Videojuego> nuevoVideojuego() {
        return videojuegoSink.asFlux();
    }
}