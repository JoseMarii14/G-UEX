package es.unex.aos.mscontenido.controller;

import es.unex.aos.mscontenido.model.*;
import es.unex.aos.mscontenido.repository.*;
import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import org.springframework.boot.CommandLineRunner;
import org.springframework.context.annotation.Bean;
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
    public ResponseEntity<Videojuego> crear(@Valid @RequestBody VideojuegoRequest req) {
        var dev = devRepo.findById(req.desarrolladorId()).orElse(null);
        var gen = generoRepo.findById(req.generoId()).orElse(null);
        if (dev == null || gen == null) return ResponseEntity.badRequest().build();

        var plats = platRepo.findAllById(req.plataformaIds());
        Videojuego nuevo = new Videojuego(req.titulo(), req.anioLanzamiento(), dev, gen, plats);
        return ResponseEntity.ok(juegoRepo.save(nuevo));
    }

    @PutMapping("/{id}")
    public ResponseEntity<Videojuego> actualizar(@PathVariable Long id, @Valid @RequestBody VideojuegoRequest req) {
        return juegoRepo.findById(id).map(juego -> {
            var dev = devRepo.findById(req.desarrolladorId()).orElse(null);
            var gen = generoRepo.findById(req.generoId()).orElse(null);
            if (dev == null || gen == null) return ResponseEntity.badRequest().<Videojuego>build();

            juego.setTitulo(req.titulo());
            juego.setAnioLanzamiento(req.anioLanzamiento());
            juego.setDesarrollador(dev);
            juego.setGenero(gen);
            juego.setPlataformas(platRepo.findAllById(req.plataformaIds()));
            return ResponseEntity.ok(juegoRepo.save(juego));
        }).orElse(ResponseEntity.notFound().build());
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
                var cdpr = devRepo.save(new Desarrollador("CD Projekt Red", "Polonia"));
                var larian = devRepo.save(new Desarrollador("Larian Studios", "Bélgica"));
                var rpg = generoRepo.save(new Genero("RPG"));
                var pc = platRepo.save(new Plataforma("PC"));
                var ps5 = platRepo.save(new Plataforma("PS5"));

                juegoRepo.save(new Videojuego("The Witcher 3", 2015, cdpr, rpg, List.of(pc, ps5)));
                juegoRepo.save(new Videojuego("Baldur's Gate 3", 2023, larian, rpg, List.of(pc, ps5)));
            }
        };
    }
}