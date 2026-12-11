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
DELIMITER ;