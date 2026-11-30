package es.unex.aos.msgateway.dto;

import java.util.List;

public record Videojuego(
    Long id,
    String titulo,
    Integer anioLanzamiento,
    Desarrollador desarrollador,
    Genero genero,
    List<Plataforma> plataformas
) {}