package es.unex.aos.msgateway.controller;

import es.unex.aos.msgateway.dto.*;
import org.springframework.core.ParameterizedTypeReference;
import org.springframework.graphql.data.method.annotation.*;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Controller;
import org.springframework.web.client.RestClient;
// Necesarios para el Ejercicio 5 (suscripciones)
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

        // TODO Ejercicio 5: declarar el Sink que emitirá los videojuegos nuevos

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
                                                .queryParamIfPresent("desarrollador",
                                                                Optional.ofNullable(desarrollador))
                                                .queryParamIfPresent("plataforma", Optional.ofNullable(plataforma))
                                                .build())
                                .retrieve()
                                .body(new ParameterizedTypeReference<List<Videojuego>>() {
                                });
        }

        @QueryMapping
        public Videojuego videojuegoPorId(@Argument Long id) {
                return contenidoClient.get()
                                .uri("/api/videojuegos/{id}", id)
                                .retrieve()
                                .body(Videojuego.class);
        }

        @QueryMapping
        public List<Desarrollador> desarrolladores() {
                return contenidoClient.get()
                                .uri("/api/desarrolladores")
                                .retrieve()
                                .body(new ParameterizedTypeReference<List<Desarrollador>>() {
                                });
        }

        @QueryMapping
        public List<Genero> generos() {
                return contenidoClient.get()
                                .uri("/api/generos")
                                .retrieve()
                                .body(new ParameterizedTypeReference<List<Genero>>() {
                                });
        }

        @QueryMapping
        public List<Plataforma> plataformas() {
                return contenidoClient.get()
                                .uri("/api/plataformas")
                                .retrieve()
                                .body(new ParameterizedTypeReference<List<Plataforma>>() {
                                });
        }

        // TODO Ejercicio 2: consultas de usuarios y reseñas (microservicio msusuario,
        // usuarioClient)
        // - usuarios() -> GET /api/usuarios
        // - usuarioPorId(id) -> GET /api/usuarios/{id}
        // - resenas(videojuegoId, usuarioId) -> GET
        // /api/resenas?videojuegoId=...&usuarioId=... (ambos opcionales)

        // --- RELACIONES CRUZADAS ENTRE MICROSERVICIOS (@SchemaMapping) ---

        // TODO Ejercicio 3: resolvers de campo que unen los dos microservicios
        // - Videojuego.resenas -> GET /api/resenas?videojuegoId=... (msusuario)
        // - Usuario.resenas -> GET /api/resenas?usuarioId=... (msusuario)
        // - Resena.videojuego -> GET /api/videojuegos/{id} (mscontenido)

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
                                "plataformaIds", plataformaIds);

                Videojuego creado = contenidoClient.post()
                                .uri("/api/videojuegos")
                                .contentType(MediaType.APPLICATION_JSON)
                                .body(body)
                                .retrieve()
                                .body(Videojuego.class);

                // TODO Ejercicio 5: emitir el videojuego creado a los suscriptores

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
                                "plataformaIds", plataformaIds);

                return contenidoClient.put()
                                .uri("/api/videojuegos/{id}", id)
                                .contentType(MediaType.APPLICATION_JSON)
                                .body(body)
                                .retrieve()
                                .body(Videojuego.class);
        }

        @MutationMapping
        public Boolean eliminarVideojuego(@Argument Long id) {
                // 1. Borramos el videojuego en mscontenido (si no existe, lanza 404 y no
                // seguimos)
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

        // Mutaciones de usuarios: ya implementadas. Funcionarán en cuanto se declaren
        // en el schema (Ejercicio 4).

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
        public Usuario actualizarUsuario(
                        @Argument Long id,
                        @Argument String nombre,
                        @Argument String email) {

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
                // msusuario borra también todas las reseñas del usuario
                usuarioClient.delete()
                                .uri("/api/usuarios/{id}", id)
                                .retrieve()
                                .toBodilessEntity();
                return true;
        }

        // TODO Ejercicio 4: mutaciones de reseñas (microservicio msusuario, usuarioClient)
        // - crearResena(puntuacion, comentario, videojuegoId, usuarioId) -> POST
        // /api/resenas
        // (antes, comprobar en mscontenido que el videojuego existe: GET
        // /api/videojuegos/{id})
        // - actualizarResena(id, puntuacion, comentario) -> PUT /api/resenas/{id}
        // - eliminarResena(id) -> DELETE /api/resenas/{id}

        // --- SUBSCRIPTIONS ---

        // TODO Ejercicio 5: suscripción nuevoVideojuego, que devuelve el Flux del Sink
}
