package es.unex.aos.mscontenido.repository;

import es.unex.aos.mscontenido.model.*;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.List;

public interface VideojuegoRepository extends JpaRepository<Videojuego, Long> {
    List<Videojuego> findByTituloContainingIgnoreCase(String titulo);
    List<Videojuego> findByGeneroNombreIgnoreCase(String genero);
    List<Videojuego> findByDesarrolladorNombreIgnoreCase(String desarrollador);
    List<Videojuego> findByPlataformasNombreIgnoreCase(String plataforma);
}