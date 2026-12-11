CREATE DATABASE IF NOT EXISTS asistencia;
USE asistencia;

CREATE TABLE IF NOT EXISTS personas (
  id INT AUTO_INCREMENT PRIMARY KEY,
  nombre VARCHAR(100) NOT NULL
);

CREATE TABLE IF NOT EXISTS asistencias (
  id INT AUTO_INCREMENT PRIMARY KEY,
  persona_id INT NOT NULL,
  fecha_hora DATETIME NOT NULL,
  FOREIGN KEY (persona_id) REFERENCES personas(id)
);

DROP PROCEDURE IF EXISTS registrar_asistencia;

DELIMITER //
CREATE PROCEDURE registrar_asistencia(IN p_persona_id INT)
BEGIN
  INSERT INTO asistencias (persona_id, fecha_hora)
  VALUES (p_persona_id, NOW());
END //

DROP PROCEDURE IF EXISTS reporte_asistencias;

DELIMITER //
CREATE PROCEDURE reporte_asistencias(IN p_dia DATE)
BEGIN
  SELECT p.nombre, a.fecha_hora
  FROM asistencias a
  JOIN personas p ON p.id = a.persona_id
  WHERE a.fecha_hora >= p_dia
    AND a.fecha_hora <  p_dia + INTERVAL 1 DAY
  ORDER BY a.fecha_hora;
END //

DELIMITER ;
