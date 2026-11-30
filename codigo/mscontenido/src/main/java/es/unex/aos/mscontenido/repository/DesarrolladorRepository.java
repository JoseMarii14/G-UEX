package es.unex.aos.mscontenido.repository;

import es.unex.aos.mscontenido.model.Desarrollador;
import org.springframework.data.jpa.repository.JpaRepository;

public interface DesarrolladorRepository extends JpaRepository<Desarrollador, Long> {
}