
/*!50503 SET NAMES utf8mb4 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;

CREATE DATABASE /*!32312 IF NOT EXISTS*/ `asistencia` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci */ /*!80016 DEFAULT ENCRYPTION='N' */;

USE `asistencia`;
CREATE TABLE IF NOT EXISTS `asistencias` (
  `id` int NOT NULL AUTO_INCREMENT,
  `persona_id` int NOT NULL,
  `fecha_hora` datetime NOT NULL,
  PRIMARY KEY (`id`),
  KEY `persona_id` (`persona_id`),
  CONSTRAINT `asistencias_ibfk_1` FOREIGN KEY (`persona_id`) REFERENCES `personas` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
CREATE TABLE IF NOT EXISTS `personas` (
  `id` int NOT NULL AUTO_INCREMENT,
  `nombre` varchar(100) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
CREATE TABLE IF NOT EXISTS `rostros` (
  `id` int NOT NULL AUTO_INCREMENT,
  `persona_id` int NOT NULL,
  `embedding` blob NOT NULL,
  PRIMARY KEY (`id`),
  KEY `persona_id_idx` (`persona_id`),
  CONSTRAINT `persona_id` FOREIGN KEY (`persona_id`) REFERENCES `personas` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
DELIMITER ;;
DROP PROCEDURE IF EXISTS `guardar_rostro` ;;
CREATE PROCEDURE `guardar_rostro`(IN p_persona_id INT, IN p_embedding BLOB)
BEGIN
  INSERT INTO rostros (persona_id, embedding)
  VALUES (p_persona_id, p_embedding);
END ;;
DELIMITER ;
DELIMITER ;;
DROP PROCEDURE IF EXISTS `obtener_rostros` ;;
CREATE PROCEDURE `obtener_rostros`()
BEGIN
  SELECT r.persona_id, p.nombre, r.embedding
  FROM rostros r
  JOIN personas p ON p.id = r.persona_id;
END ;;
DELIMITER ;
DELIMITER ;;
DROP PROCEDURE IF EXISTS `registrar_asistencia` ;;
CREATE PROCEDURE `registrar_asistencia`(IN p_persona_id INT)
BEGIN
  INSERT INTO asistencias (persona_id, fecha_hora)
  VALUES (p_persona_id, NOW());
END ;;
DELIMITER ;
DELIMITER ;;
DROP PROCEDURE IF EXISTS `reporte_asistencias` ;;
CREATE PROCEDURE `reporte_asistencias`(IN p_dia DATE)
BEGIN
  -- Devuelve las asistencias de un día, con el nombre de cada persona.
  -- Usamos un rango (desde el día hasta el día siguiente) en lugar de
  -- DATE(fecha_hora) = p_dia, porque así MySQL puede usar un índice
  -- si la tabla crece.
  SELECT p.nombre, a.fecha_hora
  FROM asistencias a
  JOIN personas p ON p.id = a.persona_id
  WHERE a.fecha_hora >= p_dia
    AND a.fecha_hora <  p_dia + INTERVAL 1 DAY
  ORDER BY a.fecha_hora;
END ;;
DELIMITER ;

/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;

