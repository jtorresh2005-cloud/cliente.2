-- MEYER SPA / Bloque 1. Compatible con MariaDB 10.4 y MySQL 8.
-- Antes de ejecutar: realizar una copia de seguridad de meyer_spa_db.
-- No elimina roles históricos, usuarios, contraseñas ni tablas anteriores.
USE `meyer_spa_db`;

CREATE TABLE IF NOT EXISTS `rbac_rol` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `nombre` VARCHAR(60) NOT NULL,
  `descripcion` VARCHAR(255) DEFAULT '',
  `sistema` TINYINT(1) NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_rbac_rol_nombre` (`nombre`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS `rbac_permiso` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `codigo` VARCHAR(100) NOT NULL,
  `modulo` VARCHAR(80) NOT NULL,
  `descripcion` VARCHAR(180) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_rbac_permiso_codigo` (`codigo`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS `rbac_rol_permiso` (
  `rol_id` INT NOT NULL,
  `permiso_id` INT NOT NULL,
  PRIMARY KEY (`rol_id`, `permiso_id`),
  CONSTRAINT `fk_rbac_rol_permiso_rol` FOREIGN KEY (`rol_id`) REFERENCES `rbac_rol` (`id`),
  CONSTRAINT `fk_rbac_rol_permiso_permiso` FOREIGN KEY (`permiso_id`) REFERENCES `rbac_permiso` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS `rbac_token_contrasena` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `usuario_id` INT NOT NULL,
  `token_hash` VARCHAR(64) NOT NULL,
  `creado_en` DATETIME NOT NULL,
  `vence_en` DATETIME NOT NULL,
  `usado_en` DATETIME NULL,
  `habilita_activacion` TINYINT(1) NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_rbac_token_contrasena_hash` (`token_hash`),
  KEY `ix_rbac_token_contrasena_usuario` (`usuario_id`),
  CONSTRAINT `fk_rbac_token_contrasena_usuario` FOREIGN KEY (`usuario_id`) REFERENCES `rbac_usuario` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

INSERT INTO `rbac_permiso` (`codigo`, `modulo`, `descripcion`)
SELECT 'horarios.ver', 'Horarios', 'Visualizar horarios y turnos'
WHERE NOT EXISTS (SELECT 1 FROM `rbac_permiso` WHERE `codigo` = 'horarios.ver');

INSERT INTO `rbac_rol` (`nombre`, `descripcion`, `sistema`)
SELECT 'super_admin', 'Administración maestra del sistema', 1
WHERE NOT EXISTS (SELECT 1 FROM `rbac_rol` WHERE `nombre` = 'super_admin');

-- El administrador mantiene acceso a horarios; auxiliares y clientes
-- reciben horarios.ver solamente cuando se marque desde Roles y privilegios.
INSERT IGNORE INTO `rbac_rol_permiso` (`rol_id`, `permiso_id`)
SELECT r.id, p.id FROM `rbac_rol` r CROSS JOIN `rbac_permiso` p
WHERE r.nombre IN ('super_admin', 'administrador') AND p.codigo = 'horarios.ver';

-- El rol maestro tiene permisos definidos; solo puede asignarse por
-- un operador autorizado fuera del panel administrativo ordinario.
INSERT IGNORE INTO `rbac_rol_permiso` (`rol_id`, `permiso_id`)
SELECT r.id, p.id FROM `rbac_rol` r CROSS JOIN `rbac_permiso` p
WHERE r.nombre = 'super_admin';

-- No se elimina 'especialista': podrían existir FK y cuentas históricas.
-- La API bloquea su uso y lo retira de altas, asignaciones y listados.
