package es.unex.aos.mscontenido.model;

import jakarta.persistence.*;
import java.util.List;

@Entity
public class Videojuego {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    private String titulo;
    private Integer anioLanzamiento;

    @ManyToOne
    private Desarrollador desarrollador;

    @ManyToOne
    private Genero genero;

    @ManyToMany
    private List<Plataforma> plataformas;

    public Videojuego() {}
    public Videojuego(String titulo, Integer anioLanzamiento, Desarrollador desarrollador, Genero genero, List<Plataforma> plataformas) {
        this.titulo = titulo;
        this.anioLanzamiento = anioLanzamiento;
        this.desarrollador = desarrollador;
        this.genero = genero;
        this.plataformas = plataformas;
    }

    public Long getId() { return id; }
    public String getTitulo() { return titulo; }
    public void setTitulo(String titulo) { this.titulo = titulo; }
    public Integer getAnioLanzamiento() { return anioLanzamiento; }
    public void setAnioLanzamiento(Integer anioLanzamiento) { this.anioLanzamiento = anioLanzamiento; }
    public Desarrollador getDesarrollador() { return desarrollador; }
    public void setDesarrollador(Desarrollador desarrollador) { this.desarrollador = desarrollador; }
    public Genero getGenero() { return genero; }
    public void setGenero(Genero genero) { this.genero = genero; }
    public List<Plataforma> getPlataformas() { return plataformas; }
    public void setPlataformas(List<Plataforma> plataformas) { this.plataformas = plataformas; }
}