package es.unex.aos.msgateway.dto;

public record Resena(
    Long id,
    Integer puntuacion,
    String comentario,
    String fecha,
    Long videojuegoId,
    Usuario usuario
) {}