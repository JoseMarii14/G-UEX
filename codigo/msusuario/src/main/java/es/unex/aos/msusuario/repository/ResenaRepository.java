package es.unex.aos.msusuario.repository;

import es.unex.aos.msusuario.model.Resena;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.List;

public interface ResenaRepository extends JpaRepository<Resena, Long> {
    List<Resena> findByVideojuegoId(Long videojuegoId);
    List<Resena> findByUsuarioId(Long usuarioId);
}