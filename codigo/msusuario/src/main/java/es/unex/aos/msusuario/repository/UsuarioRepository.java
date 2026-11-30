package es.unex.aos.msusuario.repository;

import es.unex.aos.msusuario.model.Usuario;
import org.springframework.data.jpa.repository.JpaRepository;

public interface UsuarioRepository extends JpaRepository<Usuario, Long> {
}