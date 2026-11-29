-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Servidor: 127.0.0.1
-- Tiempo de generación: 17-11-2026 a las 17:08:53
-- Versión del servidor: 10.4.32-MariaDB
-- Versión de PHP: 8.5.1

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Base de datos: `meyer_spa_db`
--

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `rbac_usuario`
--

CREATE TABLE `rbac_usuario` (
  `id` int(11) NOT NULL,
  `nombre` varchar(120) NOT NULL,
  `correo` varchar(160) NOT NULL,
  `password_hash` varchar(255) NOT NULL,
  `activo` tinyint(1) NOT NULL,
  `rol_id` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `rbac_usuario`
--

INSERT INTO `rbac_usuario` (`id`, `nombre`, `correo`, `password_hash`, `activo`, `rol_id`) VALUES
(1, 'joel franco', 'jfrancoariza@gmail.com', 'scrypt:32768:8:1$Q8bzkD4CmDDX0tBg$db7c0ba2ff043d1ef8892597d271f999e6c887aee2299affd732792f7a422ba67d593d8d1ffab5b2143aa67d080aa55827701cb0b5c161153b07c61ad3b81a52', 1, 1),
(2, 'andresmamamonda', 'andres@gmail.com', 'scrypt:32768:8:1$qO5rGzLsRN4fKQEf$d4f66de34d78e982b7f23f24a4b26e10fad29bb6389796eedf2fe874ee28ffc3af48129b3bf11ae7d0d5eef51e12da7907c5db6a459c9ed3c507d53a02b1da77', 1, 4),
(3, 'luis', 'luis@gmail.com', 'scrypt:32768:8:1$VN19R285FFZb9jnd$64738b49fde4d795e9e8600c272a2cd96ce3ab1aca8036d20a6eebe1027ab1cfb2e5effa76f21e0c884eeba3cbf6a8142a6379a391753a3e285553c54196f220', 1, 4),
(4, 'andres', 'andreshernandez@gmail.com', 'scrypt:32768:8:1$WOqsQecNuUU25gNL$5dcb79e0649a2f890028c47be3704659483e7ed25bea4174488bffd58feb4ea4be9feb93725d4f8dcad0b87b00b02bf130a09c4f8a8762e59291862e40257cff', 1, 1),
(5, 'angel', 'angel@gmail.com', 'scrypt:32768:8:1$50fpaGjTWJA6KbhS$c800fd710c96a4df29c10362ee2588cc026efd0ed8a3d373d073dbb6c595a80d973bcc6d7c871ddf82d6c7ef56cc8ee9acd418629816cbf9c4542c19fc6b577b', 1, 4),
(6, 'andrea', 'andrea@gmail.com', 'scrypt:32768:8:1$VMjkpw9Nt4ImHKNI$2297f23a18eb142144784a7b28d4d9e694ae74bf15c01ca1f6c967a8e16402ce326aa34802353ff90a84649119a111210635947b95a36da9c933abba95baf96c', 1, 2),
(7, 'Andres Hernandez', 'andres_123@gmail.com', 'scrypt:32768:8:1$VBE26V0tTwBWwOsv$b5a06beb76ba609ca3e11b34e93315fbfa032902368f7d6a9ecd7b8daf0e880a7b36a9e184470512dd76821430823e42768c02987dea79e7b9cd59ee2b794e76', 1, 2),
(8, 'Cliente Andres', 'cliente123@gmail.com', 'scrypt:32768:8:1$8UHWNAwlJmedqtPk$8a2c93fa63bbe86c5154e6c6a5b7754e82449db8ce21ddc65444244ea8b8c4fc302326173f5dff4f24af2b6bbacfca7d978260cc95d90dbfd475d2cbe99b0bce', 1, 4);

--
-- Índices para tablas volcadas
--

--
-- Indices de la tabla `rbac_usuario`
--
ALTER TABLE `rbac_usuario`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `ix_rbac_usuario_correo` (`correo`),
  ADD KEY `rol_id` (`rol_id`);

--
-- AUTO_INCREMENT de las tablas volcadas
--

--
-- AUTO_INCREMENT de la tabla `rbac_usuario`
--
ALTER TABLE `rbac_usuario`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=9;

--
-- Restricciones para tablas volcadas
--

--
-- Filtros para la tabla `rbac_usuario`
--
ALTER TABLE `rbac_usuario`
  ADD CONSTRAINT `rbac_usuario_ibfk_1` FOREIGN KEY (`rol_id`) REFERENCES `rbac_rol` (`id`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
