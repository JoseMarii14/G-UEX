package es.unex.aos.msusuario.controller;

import es.unex.aos.msusuario.model.*;
import es.unex.aos.msusuario.repository.*;
import jakarta.validation.Valid;
import jakarta.validation.constraints.*;
import org.springframework.boot.CommandLineRunner;
import org.springframework.context.annotation.Bean;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.bind.annotation.*;

import java.time.LocalDate;
import java.util.List;

@RestController
@RequestMapping("/api")
public class UsuarioResenaController {

    private final UsuarioRepository usuarioRepo;
    private final ResenaRepository resenaRepo;

    public UsuarioResenaController(UsuarioRepository usuarioRepo, ResenaRepository resenaRepo) {
        this.usuarioRepo = usuarioRepo;
        this.resenaRepo = resenaRepo;
    }

    public record NuevaResenaRequest(
        @NotNull @Min(1) @Max(5) Integer puntuacion,
        @NotBlank String comentario,
        @NotNull Long videojuegoId,
        @NotNull Long usuarioId
    ) {}

    public record ActualizarResenaRequest(
        @NotNull @Min(1) @Max(5) Integer puntuacion,
        @NotBlank String comentario
    ) {}

    // --- Endpoints de Usuarios ---
    @GetMapping("/usuarios")
    public List<Usuario> listarUsuarios() {
        return usuarioRepo.findAll();
    }

    @GetMapping("/usuarios/{id}")
    public ResponseEntity<Usuario> obtenerUsuario(@PathVariable Long id) {
        return usuarioRepo.findById(id)
                .map(ResponseEntity::ok)
                .orElse(ResponseEntity.notFound().build());
    }

    @PostMapping("/usuarios")
    public Usuario crearUsuario(@Valid @RequestBody Usuario usuario) {
        return usuarioRepo.save(usuario);
    }

    @PutMapping("/usuarios/{id}")
    public ResponseEntity<Usuario> actualizarUsuario(@PathVariable Long id, @Valid @RequestBody Usuario datos) {
        return usuarioRepo.findById(id).map(usuario -> {
            usuario.setNombre(datos.getNombre());
            usuario.setEmail(datos.getEmail());
            return ResponseEntity.ok(usuarioRepo.save(usuario));
        }).orElse(ResponseEntity.notFound().build());
    }

    @DeleteMapping("/usuarios/{id}")
    @Transactional
    public ResponseEntity<Void> eliminarUsuario(@PathVariable Long id) {
        if (!usuarioRepo.existsById(id)) return ResponseEntity.notFound().build();
        // Borrado en cascada: primero las reseñas del usuario, después el usuario
        resenaRepo.deleteAll(resenaRepo.findByUsuarioId(id));
        usuarioRepo.deleteById(id);
        return ResponseEntity.noContent().build();
    }

    // --- Endpoints de Reseñas ---
    @GetMapping("/resenas")
    public List<Resena> listarResenas(
            @RequestParam(required = false) Long videojuegoId,
            @RequestParam(required = false) Long usuarioId) {
        if (videojuegoId != null) return resenaRepo.findByVideojuegoId(videojuegoId);
        if (usuarioId != null) return resenaRepo.findByUsuarioId(usuarioId);
        return resenaRepo.findAll();
    }

    @PostMapping("/resenas")
    public ResponseEntity<?> crearResena(@Valid @RequestBody NuevaResenaRequest req) {
        var usuario = usuarioRepo.findById(req.usuarioId()).orElse(null);
        if (usuario == null) {
            return ResponseEntity.status(HttpStatus.NOT_FOUND)
                    .body("El usuario con ID " + req.usuarioId() + " no existe");
        }
        Resena nueva = new Resena(null, req.puntuacion(), req.comentario(), LocalDate.now(), req.videojuegoId(), usuario);
        return ResponseEntity.ok(resenaRepo.save(nueva));
    }

    @PutMapping("/resenas/{id}")
    public ResponseEntity<Resena> actualizarResena(@PathVariable Long id, @Valid @RequestBody ActualizarResenaRequest req) {
        return resenaRepo.findById(id).map(resena -> {
            resena.setPuntuacion(req.puntuacion());
            resena.setComentario(req.comentario());
            return ResponseEntity.ok(resenaRepo.save(resena));
        }).orElse(ResponseEntity.notFound().build());
    }

    @DeleteMapping("/resenas/{id}")
    public ResponseEntity<Void> eliminarResena(@PathVariable Long id) {
        if (!resenaRepo.existsById(id)) return ResponseEntity.notFound().build();
        resenaRepo.deleteById(id);
        return ResponseEntity.noContent().build();
    }

    // Lo usa el gateway al borrar un videojuego, para no dejar reseñas huérfanas
    @DeleteMapping("/resenas")
    @Transactional
    public ResponseEntity<Void> eliminarResenasDeVideojuego(@RequestParam Long videojuegoId) {
        resenaRepo.deleteAll(resenaRepo.findByVideojuegoId(videojuegoId));
        return ResponseEntity.noContent().build();
    }

    @Bean
    CommandLineRunner cargarDatosUsuarios() {
        return args -> {
            if (usuarioRepo.count() == 0) {
                var u1 = usuarioRepo.save(new Usuario(null, "Joel", "joel@unex.es"));
                var u2 = usuarioRepo.save(new Usuario(null, "José María", "josema@unex.es"));

                resenaRepo.save(new Resena(null, 5, "Obra maestra absoluta del RPG", LocalDate.now(), 1L, u1));
                resenaRepo.save(new Resena(null, 5, "Libertad total de decisiones", LocalDate.now(), 2L, u2));
            }
        };
    }
}