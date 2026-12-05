package es.unex.aos.mscontenido.controller;

import es.unex.aos.mscontenido.model.*;
import es.unex.aos.mscontenido.repository.*;
import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import org.springframework.boot.CommandLineRunner;
import org.springframework.context.annotation.Bean;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/videojuegos")
public class ContenidoController {

    private final VideojuegoRepository juegoRepo;
    private final DesarrolladorRepository devRepo;
    private final GeneroRepository generoRepo;
    private final PlataformaRepository platRepo;

    public ContenidoController(VideojuegoRepository juegoRepo, DesarrolladorRepository devRepo,
                               GeneroRepository generoRepo, PlataformaRepository platRepo) {
        this.juegoRepo = juegoRepo;
        this.devRepo = devRepo;
        this.generoRepo = generoRepo;
        this.platRepo = platRepo;
    }

    public record VideojuegoRequest(
        @NotBlank String titulo,
        @NotNull Integer anioLanzamiento,
        @NotNull Long desarrolladorId,
        @NotNull Long generoId,
        @NotNull List<Long> plataformaIds
    ) {}

    @GetMapping
    public List<Videojuego> listar(
            @RequestParam(required = false) String titulo,
            @RequestParam(required = false) String genero,
            @RequestParam(required = false) String desarrollador,
            @RequestParam(required = false) String plataforma) {
        if (titulo != null) return juegoRepo.findByTituloContainingIgnoreCase(titulo);
        if (genero != null) return juegoRepo.findByGeneroNombreIgnoreCase(genero);
        if (desarrollador != null) return juegoRepo.findByDesarrolladorNombreIgnoreCase(desarrollador);
        if (plataforma != null) return juegoRepo.findByPlataformasNombreIgnoreCase(plataforma);
        return juegoRepo.findAll();
    }

    @GetMapping("/{id}")
    public ResponseEntity<Videojuego> obtenerPorId(@PathVariable Long id) {
        return juegoRepo.findById(id)
                .map(ResponseEntity::ok)
                .orElse(ResponseEntity.notFound().build());
    }

    @PostMapping
    public ResponseEntity<?> crear(@Valid @RequestBody VideojuegoRequest req) {
        String error = validarReferencias(req);
        if (error != null) return ResponseEntity.badRequest().body(error);

        var dev = devRepo.findById(req.desarrolladorId()).orElseThrow();
        var gen = generoRepo.findById(req.generoId()).orElseThrow();
        var plats = platRepo.findAllById(req.plataformaIds());
        Videojuego nuevo = new Videojuego(req.titulo(), req.anioLanzamiento(), dev, gen, plats);
        return ResponseEntity.ok(juegoRepo.save(nuevo));
    }

    @PutMapping("/{id}")
    public ResponseEntity<?> actualizar(@PathVariable Long id, @Valid @RequestBody VideojuegoRequest req) {
        var juego = juegoRepo.findById(id).orElse(null);
        if (juego == null) {
            return ResponseEntity.status(HttpStatus.NOT_FOUND).body("El videojuego con ID " + id + " no existe");
        }
        String error = validarReferencias(req);
        if (error != null) return ResponseEntity.badRequest().body(error);

        juego.setTitulo(req.titulo());
        juego.setAnioLanzamiento(req.anioLanzamiento());
        juego.setDesarrollador(devRepo.findById(req.desarrolladorId()).orElseThrow());
        juego.setGenero(generoRepo.findById(req.generoId()).orElseThrow());
        juego.setPlataformas(platRepo.findAllById(req.plataformaIds()));
        return ResponseEntity.ok(juegoRepo.save(juego));
    }

    /** Comprueba que existan el desarrollador, el género y TODAS las plataformas. Devuelve el error o null. */
    private String validarReferencias(VideojuegoRequest req) {
        if (!devRepo.existsById(req.desarrolladorId())) {
            return "El desarrollador con ID " + req.desarrolladorId() + " no existe";
        }
        if (!generoRepo.existsById(req.generoId())) {
            return "El género con ID " + req.generoId() + " no existe";
        }
        List<Long> inexistentes = req.plataformaIds().stream()
                .distinct()
                .filter(platId -> !platRepo.existsById(platId))
                .toList();
        if (!inexistentes.isEmpty()) {
            return "Las plataformas con ID " + inexistentes + " no existen";
        }
        return null;
    }

    @DeleteMapping("/{id}")
    public ResponseEntity<Void> borrar(@PathVariable Long id) {
        if (!juegoRepo.existsById(id)) return ResponseEntity.notFound().build();
        juegoRepo.deleteById(id);
        return ResponseEntity.noContent().build();
    }

    @Bean
    CommandLineRunner cargarDatosContenido() {
        return args -> {
            if (juegoRepo.count() == 0) {
                // El orden de guardado fija los ids (1, 2, 3...): añadir siempre al final
                // Desarrolladores
                var cdpr = devRepo.save(new Desarrollador("CD Projekt Red", "Polonia"));      // 1
                var larian = devRepo.save(new Desarrollador("Larian Studios", "Bélgica"));    // 2
                var rockstar = devRepo.save(new Desarrollador("Rockstar Games", "EE. UU."));  // 3
                var nintendo = devRepo.save(new Desarrollador("Nintendo EPD", "Japón"));      // 4
                var fromsoft = devRepo.save(new Desarrollador("FromSoftware", "Japón"));      // 5
                devRepo.save(new Desarrollador("Naughty Dog", "EE. UU."));                    // 6
                devRepo.save(new Desarrollador("Mojang Studios", "Suecia"));                  // 7

                // Géneros
                var rpg = generoRepo.save(new Genero("RPG"));                                 // 1
                generoRepo.save(new Genero("Acción"));                                        // 2
                var aventura = generoRepo.save(new Genero("Aventura"));                       // 3
                var mundoAbierto = generoRepo.save(new Genero("Mundo abierto"));              // 4
                var soulslike = generoRepo.save(new Genero("Soulslike"));                     // 5
                generoRepo.save(new Genero("Sandbox"));                                       // 6

                // Plataformas
                var pc = platRepo.save(new Plataforma("PC"));                                 // 1
                var ps5 = platRepo.save(new Plataforma("PS5"));                               // 2
                var xbox = platRepo.save(new Plataforma("Xbox Series X|S"));                  // 3
                var sw = platRepo.save(new Plataforma("Nintendo Switch"));                    // 4
                var ps4 = platRepo.save(new Plataforma("PS4"));                               // 5

                // Videojuegos
                juegoRepo.save(new Videojuego("The Witcher 3", 2015, cdpr, rpg, List.of(pc, ps5)));                  // 1
                juegoRepo.save(new Videojuego("Baldur's Gate 3", 2023, larian, rpg, List.of(pc, ps5)));              // 2
                juegoRepo.save(new Videojuego("Elden Ring", 2022, fromsoft, soulslike, List.of(pc, ps5, xbox, ps4))); // 3
                juegoRepo.save(new Videojuego("The Legend of Zelda: Tears of the Kingdom", 2023, nintendo, aventura, List.of(sw))); // 4
                juegoRepo.save(new Videojuego("Grand Theft Auto VI", 2026, rockstar, mundoAbierto, List.of(ps5, xbox)));            // 5
            }
        };
    }
}