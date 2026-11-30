package es.unex.aos.msusuario.model;

import jakarta.persistence.*;
import jakarta.validation.constraints.*;
import lombok.*;
import java.time.LocalDate;

@Entity
@Data
@NoArgsConstructor
@AllArgsConstructor
public class Resena {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @NotNull
    @Min(1)
    @Max(5)
    private Integer puntuacion;

    @NotBlank
    private String comentario;

    private LocalDate fecha;

    @NotNull
    private Long videojuegoId;

    @ManyToOne
    private Usuario usuario;
}