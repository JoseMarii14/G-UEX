package es.unex.aos.mscontenido.controller;

import es.unex.aos.mscontenido.model.Desarrollador;
import es.unex.aos.mscontenido.model.Genero;
import es.unex.aos.mscontenido.model.Plataforma;
import es.unex.aos.mscontenido.repository.DesarrolladorRepository;
import es.unex.aos.mscontenido.repository.GeneroRepository;
import es.unex.aos.mscontenido.repository.PlataformaRepository;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

/**
 * Datos auxiliares del catálogo: desarrolladores, géneros y plataformas.
 * Permiten saber qué ids existen antes de crear o modificar un videojuego.
 */
@RestController
@RequestMapping("/api")
public class CatalogoController {

    private final DesarrolladorRepository devRepo;
    private final GeneroRepository generoRepo;
    private final PlataformaRepository platRepo;

    public CatalogoController(DesarrolladorRepository devRepo, GeneroRepository generoRepo,
                              PlataformaRepository platRepo) {
        this.devRepo = devRepo;
        this.generoRepo = generoRepo;
        this.platRepo = platRepo;
    }

    @GetMapping("/desarrolladores")
    public List<Desarrollador> listarDesarrolladores() {
        return devRepo.findAll();
    }

    @GetMapping("/generos")
    public List<Genero> listarGeneros() {
        return generoRepo.findAll();
    }

    @GetMapping("/plataformas")
    public List<Plataforma> listarPlataformas() {
        return platRepo.findAll();
    }
}
