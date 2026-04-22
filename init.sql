-- MySQL dump 10.13  Distrib 8.0.44, for Win64 (x86_64)
--
-- Host: localhost    Database: microcursos_uniagraria
-- ------------------------------------------------------
-- Server version	8.0.44

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Current Database: `microcursos_uniagraria`
--

/*!40000 DROP DATABASE IF EXISTS `microcursos_uniagraria`*/;

CREATE DATABASE /*!32312 IF NOT EXISTS*/ `microcursos_uniagraria` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci */ /*!80016 DEFAULT ENCRYPTION='N' */;

USE `microcursos_uniagraria`;

--
-- Table structure for table `actividades`
--

DROP TABLE IF EXISTS `actividades`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `actividades` (
  `id` int NOT NULL AUTO_INCREMENT,
  `usuario_id` int DEFAULT NULL,
  `tipo` varchar(50) NOT NULL,
  `accion` varchar(200) NOT NULL,
  `detalles` json DEFAULT NULL,
  `ip_address` varchar(45) DEFAULT NULL,
  `user_agent` text,
  `fecha_creacion` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `usuario_id` (`usuario_id`),
  CONSTRAINT `actividades_ibfk_1` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `actividades`
--

LOCK TABLES `actividades` WRITE;
/*!40000 ALTER TABLE `actividades` DISABLE KEYS */;
/*!40000 ALTER TABLE `actividades` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `actividades_crm`
--

DROP TABLE IF EXISTS `actividades_crm`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `actividades_crm` (
  `id` int NOT NULL AUTO_INCREMENT,
  `tipo` varchar(20) NOT NULL,
  `subtipo` varchar(50) DEFAULT NULL,
  `lead_id` int DEFAULT NULL,
  `usuario_id` int DEFAULT NULL,
  `asunto` varchar(200) DEFAULT NULL,
  `descripcion` text,
  `resultado` varchar(50) DEFAULT NULL,
  `duracion_minutos` int DEFAULT NULL,
  `llamada_id` int DEFAULT NULL,
  `estado` varchar(20) DEFAULT NULL,
  `fecha_vencimiento` datetime DEFAULT NULL,
  `fecha_creacion` datetime DEFAULT NULL,
  `creado_por_id` int DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `lead_id` (`lead_id`),
  KEY `usuario_id` (`usuario_id`),
  KEY `llamada_id` (`llamada_id`),
  KEY `creado_por_id` (`creado_por_id`),
  CONSTRAINT `actividades_crm_ibfk_1` FOREIGN KEY (`lead_id`) REFERENCES `leads` (`id`),
  CONSTRAINT `actividades_crm_ibfk_2` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`id`),
  CONSTRAINT `actividades_crm_ibfk_3` FOREIGN KEY (`llamada_id`) REFERENCES `voip_calls` (`id`),
  CONSTRAINT `actividades_crm_ibfk_4` FOREIGN KEY (`creado_por_id`) REFERENCES `usuario` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `actividades_crm`
--

LOCK TABLES `actividades_crm` WRITE;
/*!40000 ALTER TABLE `actividades_crm` DISABLE KEYS */;
/*!40000 ALTER TABLE `actividades_crm` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `alembic_version`
--

DROP TABLE IF EXISTS `alembic_version`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `alembic_version` (
  `version_num` varchar(32) NOT NULL,
  PRIMARY KEY (`version_num`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `alembic_version`
--

LOCK TABLES `alembic_version` WRITE;
/*!40000 ALTER TABLE `alembic_version` DISABLE KEYS */;
/*!40000 ALTER TABLE `alembic_version` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `calificacion_curso`
--

DROP TABLE IF EXISTS `calificacion_curso`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `calificacion_curso` (
  `id` int NOT NULL AUTO_INCREMENT,
  `usuario_id` int NOT NULL,
  `curso_id` int NOT NULL,
  `inscripcion_id` int DEFAULT NULL,
  `rating` int NOT NULL,
  `comentario` text COLLATE utf8mb4_unicode_ci,
  `fecha_creacion` datetime DEFAULT CURRENT_TIMESTAMP,
  `fecha_actualizacion` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `activo` tinyint(1) DEFAULT '1',
  PRIMARY KEY (`id`),
  UNIQUE KEY `unique_calificacion_usuario_curso` (`usuario_id`,`curso_id`),
  KEY `idx_calificacion_usuario` (`usuario_id`),
  KEY `idx_calificacion_curso` (`curso_id`),
  KEY `idx_calificacion_activo` (`activo`),
  KEY `idx_calificacion_inscripcion` (`inscripcion_id`),
  CONSTRAINT `calificacion_curso_ibfk_1` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`id`) ON DELETE CASCADE,
  CONSTRAINT `calificacion_curso_ibfk_2` FOREIGN KEY (`curso_id`) REFERENCES `curso` (`id`) ON DELETE CASCADE,
  CONSTRAINT `calificacion_curso_ibfk_3` FOREIGN KEY (`inscripcion_id`) REFERENCES `inscripcion` (`id`) ON DELETE SET NULL,
  CONSTRAINT `chk_rating_range` CHECK (((`rating` >= 1) and (`rating` <= 5)))
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `calificacion_curso`
--

LOCK TABLES `calificacion_curso` WRITE;
/*!40000 ALTER TABLE `calificacion_curso` DISABLE KEYS */;
INSERT INTO `calificacion_curso` VALUES (1,1,20,43,5,'bien','2026-01-06 16:18:55','2026-01-06 19:38:54',1);
INSERT INTO `calificacion_curso` VALUES (2,1,18,39,3,'me guhsavdsabda','2026-01-06 16:49:15','2026-01-06 20:52:33',1);
INSERT INTO `calificacion_curso` VALUES (3,1,27,NULL,5,'El mejor','2026-01-13 14:17:01','2026-01-13 14:17:01',1);
/*!40000 ALTER TABLE `calificacion_curso` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `calificacion_cursos`
--

DROP TABLE IF EXISTS `calificacion_cursos`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `calificacion_cursos` (
  `id` int NOT NULL AUTO_INCREMENT,
  `usuario_id` int NOT NULL,
  `cursos_id` int NOT NULL,
  `rating` int NOT NULL,
  `comentario` text COLLATE utf8mb4_unicode_ci,
  `fecha_creacion` datetime DEFAULT CURRENT_TIMESTAMP,
  `fecha_actualizacion` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `activo` tinyint(1) DEFAULT '1',
  PRIMARY KEY (`id`),
  UNIQUE KEY `unique_calificacion_usuario_cursos` (`usuario_id`,`cursos_id`),
  KEY `idx_calificacion_cursos_usuario` (`usuario_id`),
  KEY `idx_calificacion_cursos_curso` (`cursos_id`),
  KEY `idx_calificacion_cursos_activo` (`activo`),
  CONSTRAINT `calificacion_cursos_ibfk_1` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`id`) ON DELETE CASCADE,
  CONSTRAINT `calificacion_cursos_ibfk_2` FOREIGN KEY (`cursos_id`) REFERENCES `cursos` (`id`) ON DELETE CASCADE,
  CONSTRAINT `chk_rating_range_cursos` CHECK (((`rating` >= 1) and (`rating` <= 5)))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `calificacion_cursos`
--

LOCK TABLES `calificacion_cursos` WRITE;
/*!40000 ALTER TABLE `calificacion_cursos` DISABLE KEYS */;
/*!40000 ALTER TABLE `calificacion_cursos` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `call_recordings`
--

DROP TABLE IF EXISTS `call_recordings`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `call_recordings` (
  `id` int NOT NULL AUTO_INCREMENT,
  `call_id` int NOT NULL,
  `filename` varchar(200) NOT NULL,
  `file_path` varchar(500) NOT NULL,
  `file_size` int NOT NULL,
  `duration` int NOT NULL,
  `format` varchar(20) DEFAULT NULL,
  `participants` text,
  `created_by` int DEFAULT NULL,
  `created_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `call_id` (`call_id`),
  KEY `created_by` (`created_by`),
  CONSTRAINT `call_recordings_ibfk_1` FOREIGN KEY (`call_id`) REFERENCES `voip_calls` (`id`),
  CONSTRAINT `call_recordings_ibfk_2` FOREIGN KEY (`created_by`) REFERENCES `usuario` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `call_recordings`
--

LOCK TABLES `call_recordings` WRITE;
/*!40000 ALTER TABLE `call_recordings` DISABLE KEYS */;
/*!40000 ALTER TABLE `call_recordings` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `certificado`
--

DROP TABLE IF EXISTS `certificado`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `certificado` (
  `id` int NOT NULL AUTO_INCREMENT,
  `usuario_id` int NOT NULL,
  `estudiante_id` int DEFAULT NULL,
  `curso_id` int NOT NULL,
  `codigo_certificado` varchar(50) NOT NULL,
  `fecha_emision` datetime DEFAULT NULL,
  `url_certificado` varchar(200) DEFAULT NULL,
  `inscripcion_id` int DEFAULT NULL,
  `verificado` tinyint(1) DEFAULT '1',
  `fecha_verificacion` datetime DEFAULT NULL,
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `codigo_certificado` (`codigo_certificado`),
  KEY `usuario_id` (`usuario_id`),
  KEY `curso_id` (`curso_id`),
  KEY `inscripcion_id` (`inscripcion_id`),
  CONSTRAINT `certificado_ibfk_1` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`id`),
  CONSTRAINT `certificado_ibfk_2` FOREIGN KEY (`curso_id`) REFERENCES `curso` (`id`),
  CONSTRAINT `certificado_ibfk_3` FOREIGN KEY (`inscripcion_id`) REFERENCES `inscripcion` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=23 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `certificado`
--

LOCK TABLES `certificado` WRITE;
/*!40000 ALTER TABLE `certificado` DISABLE KEYS */;
INSERT INTO `certificado` VALUES (14,1,NULL,18,'CERT-1FEC456732B9','2025-12-26 16:51:46',NULL,NULL,1,NULL,'2025-12-26 11:51:46','2025-12-26 11:51:46');
INSERT INTO `certificado` VALUES (15,1,NULL,19,'CERT-4AC74DED1226','2025-12-27 02:21:41',NULL,NULL,1,NULL,'2025-12-26 21:21:41','2025-12-26 21:21:41');
INSERT INTO `certificado` VALUES (16,19,NULL,18,'CERT-FAAB222C1404','2025-12-27 16:58:10',NULL,NULL,1,NULL,'2025-12-27 11:58:10','2025-12-27 11:58:10');
INSERT INTO `certificado` VALUES (17,1,NULL,21,'CERT-A0C6A80A45D2','2025-12-29 20:41:48',NULL,NULL,1,NULL,'2025-12-29 15:41:47','2025-12-29 15:41:47');
INSERT INTO `certificado` VALUES (18,1,NULL,20,'CERT-37D698C148F9','2025-12-29 20:41:59',NULL,NULL,1,NULL,'2025-12-29 15:41:59','2025-12-29 15:41:59');
INSERT INTO `certificado` VALUES (19,2,NULL,19,'CERT-7823C841862C','2025-12-30 17:02:51',NULL,NULL,1,NULL,'2025-12-30 12:02:50','2025-12-30 12:02:50');
INSERT INTO `certificado` VALUES (20,1,NULL,23,'CERT-39E78CB7B741','2026-01-07 21:31:19',NULL,NULL,1,NULL,'2026-01-07 16:31:18','2026-01-07 16:31:18');
INSERT INTO `certificado` VALUES (21,1,NULL,24,'CERT-65CD02C7F901','2026-01-08 14:18:58',NULL,NULL,1,NULL,'2026-01-08 09:18:57','2026-01-08 09:18:57');
INSERT INTO `certificado` VALUES (22,1,NULL,27,'CERT-7AEE0280561C','2026-01-13 16:45:50',NULL,NULL,1,NULL,'2026-01-13 11:45:49','2026-01-13 11:45:49');
/*!40000 ALTER TABLE `certificado` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `chat_mensajes`
--

DROP TABLE IF EXISTS `chat_mensajes`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `chat_mensajes` (
  `id` int NOT NULL AUTO_INCREMENT,
  `remitente_id` int NOT NULL,
  `destinatario_id` int DEFAULT NULL,
  `sala_id` varchar(100) DEFAULT NULL,
  `contenido` text NOT NULL,
  `tipo` varchar(20) DEFAULT NULL,
  `archivo_url` varchar(500) DEFAULT NULL,
  `visto` tinyint(1) DEFAULT NULL,
  `fecha_envio` datetime DEFAULT NULL,
  `fecha_visto` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `remitente_id` (`remitente_id`),
  KEY `destinatario_id` (`destinatario_id`),
  CONSTRAINT `chat_mensajes_ibfk_1` FOREIGN KEY (`remitente_id`) REFERENCES `usuario` (`id`),
  CONSTRAINT `chat_mensajes_ibfk_2` FOREIGN KEY (`destinatario_id`) REFERENCES `usuario` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `chat_mensajes`
--

LOCK TABLES `chat_mensajes` WRITE;
/*!40000 ALTER TABLE `chat_mensajes` DISABLE KEYS */;
/*!40000 ALTER TABLE `chat_mensajes` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `componentes_avatar`
--

DROP TABLE IF EXISTS `componentes_avatar`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `componentes_avatar` (
  `id` int NOT NULL AUTO_INCREMENT,
  `nombre` varchar(100) NOT NULL,
  `categoria` varchar(50) NOT NULL,
  `tipo` varchar(50) NOT NULL,
  `url_imagen` varchar(500) DEFAULT NULL,
  `datos_svg` text,
  `color_default` varchar(20) DEFAULT NULL,
  `disponible` tinyint(1) DEFAULT NULL,
  `premium` tinyint(1) DEFAULT NULL,
  `precio_puntos` int DEFAULT NULL,
  `coleccion` varchar(50) DEFAULT NULL,
  `rareza` varchar(20) DEFAULT NULL,
  `fecha_creacion` datetime DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `componentes_avatar`
--

LOCK TABLES `componentes_avatar` WRITE;
/*!40000 ALTER TABLE `componentes_avatar` DISABLE KEYS */;
/*!40000 ALTER TABLE `componentes_avatar` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `configuracion_bot`
--

DROP TABLE IF EXISTS `configuracion_bot`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `configuracion_bot` (
  `id` int NOT NULL AUTO_INCREMENT,
  `clave` varchar(50) NOT NULL,
  `valor` text,
  `tipo` varchar(20) DEFAULT NULL,
  `descripcion` varchar(200) DEFAULT NULL,
  `categoria` varchar(50) DEFAULT NULL,
  `activo` tinyint(1) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `clave` (`clave`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `configuracion_bot`
--

LOCK TABLES `configuracion_bot` WRITE;
/*!40000 ALTER TABLE `configuracion_bot` DISABLE KEYS */;
/*!40000 ALTER TABLE `configuracion_bot` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `contenidos_modulo`
--

DROP TABLE IF EXISTS `contenidos_modulo`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `contenidos_modulo` (
  `id` int NOT NULL AUTO_INCREMENT,
  `modulo_id` int NOT NULL,
  `tipo` varchar(50) DEFAULT NULL,
  `titulo` varchar(200) DEFAULT NULL,
  `contenido` text,
  `url` varchar(500) DEFAULT NULL,
  `orden` int DEFAULT NULL,
  `duracion_minutos` int DEFAULT NULL,
  `activo` tinyint(1) DEFAULT NULL,
  `fecha_creacion` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `modulo_id` (`modulo_id`),
  CONSTRAINT `contenidos_modulo_ibfk_1` FOREIGN KEY (`modulo_id`) REFERENCES `modulos` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `contenidos_modulo`
--

LOCK TABLES `contenidos_modulo` WRITE;
/*!40000 ALTER TABLE `contenidos_modulo` DISABLE KEYS */;
/*!40000 ALTER TABLE `contenidos_modulo` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `conversaciones_bot`
--

DROP TABLE IF EXISTS `conversaciones_bot`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `conversaciones_bot` (
  `id` int NOT NULL AUTO_INCREMENT,
  `usuario_id` int DEFAULT NULL,
  `lead_id` int DEFAULT NULL,
  `session_id` varchar(100) DEFAULT NULL,
  `canal` varchar(20) DEFAULT NULL,
  `telefono` varchar(20) DEFAULT NULL,
  `whatsapp_id` varchar(50) DEFAULT NULL,
  `mensaje_usuario` text,
  `respuesta_bot` text,
  `intent` varchar(50) DEFAULT NULL,
  `confianza` float DEFAULT NULL,
  `contexto` json DEFAULT NULL,
  `requiere_humano` tinyint(1) DEFAULT NULL,
  `transferido_a` int DEFAULT NULL,
  `satisfaccion` int DEFAULT NULL,
  `resuelto` tinyint(1) DEFAULT NULL,
  `fecha_creacion` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `usuario_id` (`usuario_id`),
  KEY `lead_id` (`lead_id`),
  KEY `transferido_a` (`transferido_a`),
  KEY `ix_conversaciones_bot_session_id` (`session_id`),
  CONSTRAINT `conversaciones_bot_ibfk_1` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`id`),
  CONSTRAINT `conversaciones_bot_ibfk_2` FOREIGN KEY (`lead_id`) REFERENCES `leads` (`id`),
  CONSTRAINT `conversaciones_bot_ibfk_3` FOREIGN KEY (`transferido_a`) REFERENCES `usuario` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `conversaciones_bot`
--

LOCK TABLES `conversaciones_bot` WRITE;
/*!40000 ALTER TABLE `conversaciones_bot` DISABLE KEYS */;
/*!40000 ALTER TABLE `conversaciones_bot` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `curso`
--

DROP TABLE IF EXISTS `curso`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `curso` (
  `id` int NOT NULL AUTO_INCREMENT,
  `codigo` varchar(20) NOT NULL,
  `nombre` varchar(150) NOT NULL,
  `descripcion` text,
  `modalidad` varchar(50) NOT NULL,
  `duracion_horas` int DEFAULT NULL,
  `nivel` varchar(50) DEFAULT NULL,
  `instructor` varchar(100) DEFAULT NULL,
  `precio` float DEFAULT NULL,
  `tiene_insignia` tinyint(1) DEFAULT NULL,
  `imagen_url` varchar(200) DEFAULT NULL,
  `fecha_creacion` datetime DEFAULT NULL,
  `activo` tinyint(1) DEFAULT NULL,
  `rating_promedio` float DEFAULT '0',
  `total_calificaciones` int DEFAULT '0',
  PRIMARY KEY (`id`),
  UNIQUE KEY `codigo` (`codigo`)
) ENGINE=InnoDB AUTO_INCREMENT=28 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `curso`
--

LOCK TABLES `curso` WRITE;
/*!40000 ALTER TABLE `curso` DISABLE KEYS */;
INSERT INTO `curso` VALUES (18,'CUR-2025-0001','Introducción a la Agroecología','hola hola holas','virtual',1,'Básico','Profesor Addddd',8888890,0,'/api/admin/media/cursos/273e0f0f0450_Triptico_del_Jardin_de_las_delicias.jpg','2025-12-26 16:48:11',1,5,1);
INSERT INTO `curso` VALUES (19,'CUR-2025-0019','Introducción a la programación','introducccion a la preoosimfsio','virtual',1,'Básico','julian camilo quintero martinez',8888890,0,'/api/admin/media/cursos/368acfd39419_BIENVENIDOS_UNIAGRARISTAS_Post_de_Instagram_45_1.png','2025-12-27 02:16:41',1,0,0);
INSERT INTO `curso` VALUES (20,'CUR-2025-0020','programacion en htm + boostrap','cualquiera','hibrido',55,'Avanzado','julian camilo',2200,0,'/api/admin/media/cursos/295594c6621c_Triptico_del_Jardin_de_las_delicias.jpg','2025-12-27 17:02:01',1,3,1);
INSERT INTO `curso` VALUES (21,'CUR-2025-0021','Introducción a la creacion de paginas moodle','moddle para las paginas weeb','virtual',55,'Básico','Profesor julian camilo',55,0,'/api/admin/media/cursos/3d37487d0ff8_seminario_internacional_de_investiga_5.png','2025-12-29 19:46:07',1,0,0);
INSERT INTO `curso` VALUES (23,'CUR-2025-0022','Introducción a lajulian camilo','daniiiiii','virtual',1,'Básico','asdsadsadsadsadsa',5555560,0,'/api/admin/media/cursos/0e8f69ac48f3_Logo_Uniagraria_2023-231.png','2025-12-30 23:40:57',1,0,0);
INSERT INTO `curso` VALUES (24,'CUR-2025-0024','homologable','virtuallll','virtual',7,'Básico','juliiiiii',888,0,'/api/admin/media/cursos/81f1c2fc98bd_Conjunto_de_contenido_de_marketing_41.png','2025-12-31 15:12:02',1,0,0);
INSERT INTO `curso` VALUES (26,'CUR-2026-0025','prueba prueba','prueba prueba','virtual',22,'Avanzado','julian camilo',22,0,'/api/admin/media/cursos/a569279e8432_mujer_rural.jpg','2026-01-08 20:52:47',1,0,0);
INSERT INTO `curso` VALUES (27,'CUR-2026-0027','Curso de Hacking Ético y Ciberseguridad','Bienvenidos al curso de ciberseguridad y Hacking Ético desde cero, donde aprenderemos los fundamentos del hacking y practicaremos con las herramientas y vulnerabilidades más conocidas.','virtual',5,'Avanzado','pinguino de mario',0.03,0,'/api/admin/media/cursos/744397b35c0b_Captura_de_pantalla_2026-01-13_091314.png','2026-01-13 14:14:12',1,0,0);
/*!40000 ALTER TABLE `curso` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `cursos`
--

DROP TABLE IF EXISTS `cursos`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `cursos` (
  `id` int NOT NULL AUTO_INCREMENT,
  `codigo` varchar(50) DEFAULT NULL,
  `nombre` varchar(255) NOT NULL,
  `descripcion` text,
  `modalidad` varchar(50) DEFAULT 'basica',
  `duracion_horas` int DEFAULT '0',
  `nivel` varchar(50) DEFAULT 'Principiante',
  `instructor` varchar(100) DEFAULT '',
  `precio` decimal(10,2) DEFAULT '0.00',
  `imagen_url` varchar(500) DEFAULT '',
  `tiene_insignia` tinyint(1) DEFAULT '0',
  `activo` tinyint(1) DEFAULT '1',
  `fecha_creacion` datetime DEFAULT CURRENT_TIMESTAMP,
  `rating_promedio` float DEFAULT '0',
  `total_calificaciones` int DEFAULT '0',
  PRIMARY KEY (`id`),
  UNIQUE KEY `codigo` (`codigo`)
) ENGINE=InnoDB AUTO_INCREMENT=28 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `cursos`
--

LOCK TABLES `cursos` WRITE;
/*!40000 ALTER TABLE `cursos` DISABLE KEYS */;
INSERT INTO `cursos` VALUES (1,'CURSO-000001','Introducción a la Agroecología','Curso básico de fundamentos agroecológicos','basica',20,'Principiante','Docente Uniagraria',0.00,'',1,1,'2025-12-10 15:16:37',0,0);
INSERT INTO `cursos` VALUES (2,'CURSO-000002','Manejo de Suelos','Aprende técnicas para el manejo sostenible del suelo','basica',20,'Principiante','Docente Uniagraria',0.00,'',1,1,'2025-12-10 15:16:37',0,0);
INSERT INTO `cursos` VALUES (3,'CURSO-000003','Buenas Prácticas Agrícolas','Aplicación de BPA en producción agrícola','basica',20,'Principiante','Docente Uniagraria',0.00,'',1,1,'2025-12-10 15:16:37',0,0);
INSERT INTO `cursos` VALUES (9,'CURSO-000009','Curso Faltante 9',NULL,'basica',0,'Básico','',0.00,'',0,1,'2025-12-13 08:59:14',0,0);
INSERT INTO `cursos` VALUES (10,'CURSO-000010','Curso Faltante 10',NULL,'basica',0,'Básico','',0.00,'',0,1,'2025-12-13 08:59:14',0,0);
INSERT INTO `cursos` VALUES (11,'CURSO-000011','Curso Faltante 11',NULL,'basica',0,'Básico','',0.00,'',0,1,'2025-12-13 08:59:14',0,0);
INSERT INTO `cursos` VALUES (12,'CURSO-000012','Curso de Prueba Corto',NULL,'Cursos Cortos',0,'Principiante','',0.00,'',0,1,'2025-12-11 14:39:46',0,0);
INSERT INTO `cursos` VALUES (13,'CURSO-000013','Curso de Prueba Continuada',NULL,'Educación Continuada',0,'Principiante','',0.00,'',0,1,'2025-12-11 14:39:46',0,0);
INSERT INTO `cursos` VALUES (14,'CURSO-000014','Curso de Prueba Idioma',NULL,'Cursos de Idiomas',0,'Principiante','',0.00,'',0,1,'2025-12-11 14:39:46',0,0);
INSERT INTO `cursos` VALUES (15,'CURSO-000015','Curso de Prueba Libre',NULL,'Libres y Homologables',0,'Principiante','',0.00,'',0,1,'2025-12-11 14:39:46',0,0);
INSERT INTO `cursos` VALUES (17,'CUR-2025-0016','Introducción a la Agroecología','sadasdsadsadsadsadsadsadasd','virtual',1,'Básico','Profesor Addddd',8888890.00,'/api/admin/media/cursos/9130b2c3e55b_Triptico_del_Jardin_de_las_delicias.jpg',0,1,'2025-12-26 15:47:43',0,0);
INSERT INTO `cursos` VALUES (18,'CUR-2025-0001','Introducción a la Agroecología','hola hola hola','virtual',1,'Básico','Profesor Addddd',8888890.00,'/api/admin/media/cursos/273e0f0f0450_Triptico_del_Jardin_de_las_delicias.jpg',0,1,'2025-12-26 16:48:11',0,0);
INSERT INTO `cursos` VALUES (19,'CUR-2025-0019','Introducción a la programación','introducccion a la preoosimfsio','virtual',1,'Básico','julian camilo quintero martinez',8888890.00,'',0,1,'2025-12-27 02:16:41',0,0);
INSERT INTO `cursos` VALUES (20,'CUR-2025-0020','programacion en htm + boostrap','cualquiera','hibrido',55,'Avanzado','julian camilo',2200.00,'/api/admin/media/cursos/295594c6621c_Triptico_del_Jardin_de_las_delicias.jpg',0,1,'2025-12-27 17:02:01',0,0);
INSERT INTO `cursos` VALUES (21,'CUR-2025-0021','Introducción a la creacion de paginas moodle','moddle para las paginas weeb','virtual',55,'Básico','Profesor julian camilo',55.00,'/api/admin/media/cursos/3d37487d0ff8_seminario_internacional_de_investiga_5.png',0,1,'2025-12-29 19:46:07',0,0);
INSERT INTO `cursos` VALUES (23,NULL,'Introducción a lajulian camilo','daniiiiii','virtual',1,'Básico','asdsadsadsadsadsa',5555560.00,'/api/admin/media/cursos/0e8f69ac48f3_Logo_Uniagraria_2023-231.png',0,1,'2026-01-06 15:46:06',0,0);
INSERT INTO `cursos` VALUES (24,NULL,'homologable','virtuallll','virtual',8000,'Básico','juliiiiii',888.00,'/api/admin/media/cursos/81f1c2fc98bd_Conjunto_de_contenido_de_marketing_41.png',0,1,'2026-01-08 08:43:27',0,0);
INSERT INTO `cursos` VALUES (26,NULL,'prueba prueba','prueba prueba','virtual',22,'Avanzado','julian camilo',22.00,'/api/admin/media/cursos/a569279e8432_mujer_rural.jpg',0,1,'2026-01-08 15:52:57',0,0);
INSERT INTO `cursos` VALUES (27,NULL,'Curso de Hacking Ético y Ciberseguridad','Bienvenidos al curso de ciberseguridad y Hacking Ético desde cero, donde aprenderemos los fundamentos del hacking y practicaremos con las herramientas y vulnerabilidades más conocidas.','virtual',5,'Avanzado','pinguino de mario',0.03,'/api/admin/media/cursos/744397b35c0b_Captura_de_pantalla_2026-01-13_091314.png',0,1,'2026-01-13 09:14:43',0,0);
/*!40000 ALTER TABLE `cursos` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `emisora_participantes`
--

DROP TABLE IF EXISTS `emisora_participantes`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `emisora_participantes` (
  `id` int NOT NULL AUTO_INCREMENT,
  `programa_id` int DEFAULT NULL,
  `usuario_id` int DEFAULT NULL,
  `tipo` varchar(50) NOT NULL,
  `titulo` varchar(200) NOT NULL,
  `descripcion` text NOT NULL,
  `archivo_url` varchar(500) DEFAULT NULL,
  `estado` varchar(20) DEFAULT 'pendiente',
  `fecha_solicitud` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `fecha_aprobacion` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `programa_id` (`programa_id`),
  KEY `usuario_id` (`usuario_id`),
  CONSTRAINT `emisora_participantes_ibfk_1` FOREIGN KEY (`programa_id`) REFERENCES `emisora_programas` (`id`) ON DELETE CASCADE,
  CONSTRAINT `emisora_participantes_ibfk_2` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `emisora_participantes`
--

LOCK TABLES `emisora_participantes` WRITE;
/*!40000 ALTER TABLE `emisora_participantes` DISABLE KEYS */;
/*!40000 ALTER TABLE `emisora_participantes` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `emisora_preguntas`
--

DROP TABLE IF EXISTS `emisora_preguntas`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `emisora_preguntas` (
  `id` int NOT NULL AUTO_INCREMENT,
  `programa_id` int DEFAULT NULL,
  `usuario_id` int DEFAULT NULL,
  `pregunta` text NOT NULL,
  `respuesta` text,
  `fecha_pregunta` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `fecha_respuesta` timestamp NULL DEFAULT NULL,
  `estado` varchar(20) DEFAULT 'pendiente',
  `anonima` tinyint(1) DEFAULT '0',
  PRIMARY KEY (`id`),
  KEY `programa_id` (`programa_id`),
  KEY `usuario_id` (`usuario_id`),
  CONSTRAINT `emisora_preguntas_ibfk_1` FOREIGN KEY (`programa_id`) REFERENCES `emisora_programas` (`id`) ON DELETE CASCADE,
  CONSTRAINT `emisora_preguntas_ibfk_2` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `emisora_preguntas`
--

LOCK TABLES `emisora_preguntas` WRITE;
/*!40000 ALTER TABLE `emisora_preguntas` DISABLE KEYS */;
INSERT INTO `emisora_preguntas` VALUES (5,1,1,'hola como estas','bien y tu ?','2026-01-05 19:00:33','2026-01-06 00:01:00','respondida',0);
/*!40000 ALTER TABLE `emisora_preguntas` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `emisora_programas`
--

DROP TABLE IF EXISTS `emisora_programas`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `emisora_programas` (
  `id` int NOT NULL AUTO_INCREMENT,
  `nombre` varchar(100) NOT NULL,
  `descripcion` text NOT NULL,
  `icono` varchar(50) DEFAULT 'fas fa-microphone',
  `color` varchar(7) DEFAULT '#4ecdc4',
  `dias_semana` varchar(100) DEFAULT NULL,
  `hora_inicio` varchar(10) NOT NULL,
  `hora_fin` varchar(10) NOT NULL,
  `categoria` varchar(50) NOT NULL,
  `permite_preguntas` tinyint(1) DEFAULT '0',
  `permite_participacion` tinyint(1) DEFAULT '0',
  `youtube_url` varchar(500) DEFAULT NULL,
  `youtube_id` varchar(100) DEFAULT NULL,
  `activo` tinyint(1) DEFAULT '1',
  `orden` int DEFAULT '0',
  `fecha_creacion` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=12 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `emisora_programas`
--

LOCK TABLES `emisora_programas` WRITE;
/*!40000 ALTER TABLE `emisora_programas` DISABLE KEYS */;
INSERT INTO `emisora_programas` VALUES (1,'Aprende con la U','Consultas públicas sobre: Lunes: Ingeniería Civil, Miércoles: Ingeniería Mecatrónica, Viernes: Derecho','fas fa-graduation-cap','#4ecdc4','Lunes,Miércoles,Viernes','14:00','16:00','Educativo',1,0,'https://www.youtube.com/live/jfKfPfyJRdk',NULL,1,1,'2026-01-02 23:29:07');
INSERT INTO `emisora_programas` VALUES (2,'Para Ti','Reflexiones con el Padre Ángel. Frases e invitación a la reflexión diaria.','fas fa-heart','#ff6b6b','Lunes,Martes,Jueves,Viernes','08:00','08:05','Espiritual',0,0,'https://www.youtube.com/live/MizrXyxBUj4?si=kQcqjLbP6lhEu-bq',NULL,1,2,'2026-01-02 23:29:07');
INSERT INTO `emisora_programas` VALUES (3,'MyM (Mitos y Más)','Conducido por \"Las Marthas\". Temas generales, diversidad, mitos y leyendas.','fas fa-comments','#ff8e53','Jueves','20:00','21:00','Entretenimiento',0,0,'https://www.youtube.com/live/jfKfPfyJRdk',NULL,1,3,'2026-01-02 23:29:07');
INSERT INTO `emisora_programas` VALUES (4,'Cantares y Sueños','Espacio estudiantil. Emprendimientos, poesías, canciones, talento universitario.','fas fa-music','#9d4edd','Sábado','09:00','11:00','Estudiantil',0,1,'https://www.youtube.com/live/jfKfPfyJRdk',NULL,1,4,'2026-01-02 23:29:07');
INSERT INTO `emisora_programas` VALUES (5,'Hora de Hablar','Actualidad nacional e internacional. Análisis y debate de temas de interés global.','fas fa-globe-americas','#00bbf9','Lunes,Martes,Jueves,Viernes','08:00','10:00','Informativo',1,0,'https://www.youtube.com/live/jfKfPfyJRdk',NULL,1,5,'2026-01-02 23:29:07');
INSERT INTO `emisora_programas` VALUES (6,'Espacios Musicales','Variedad musical para todos. Lunes: Rock, Martes: Reguetón, Jueves: Baladas, Viernes: Salsa, Sábado: Música Colombiana.','fas fa-headphones-alt','#ffd166','Lunes,Martes,Jueves,Viernes','20:00','22:00','Musical',0,0,'https://www.youtube.com/watch?v=Kb_zM4jW9CM',NULL,1,6,'2026-01-02 23:29:07');
/*!40000 ALTER TABLE `emisora_programas` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `entrega`
--

DROP TABLE IF EXISTS `entrega`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `entrega` (
  `id` int NOT NULL AUTO_INCREMENT,
  `modulo_id` int DEFAULT NULL,
  `usuario_id` int NOT NULL,
  `archivo_url` varchar(500) NOT NULL,
  `comentario` text,
  `fecha_entrega` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `modulo_id` (`modulo_id`),
  KEY `usuario_id` (`usuario_id`),
  CONSTRAINT `entrega_ibfk_1` FOREIGN KEY (`modulo_id`) REFERENCES `modulos` (`id`),
  CONSTRAINT `entrega_ibfk_2` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `entrega`
--

LOCK TABLES `entrega` WRITE;
/*!40000 ALTER TABLE `entrega` DISABLE KEYS */;
/*!40000 ALTER TABLE `entrega` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `entregas`
--

DROP TABLE IF EXISTS `entregas`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `entregas` (
  `id` int NOT NULL AUTO_INCREMENT,
  `tarea_id` int NOT NULL,
  `usuario_id` int NOT NULL,
  `archivo_url` varchar(500) DEFAULT NULL,
  `contenido_texto` text,
  `comentario` text,
  `fecha_entrega` datetime DEFAULT NULL,
  `calificacion` float DEFAULT NULL,
  `comentario_profesor` text,
  `estado` varchar(50) DEFAULT NULL,
  `fecha_calificacion` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `tarea_id` (`tarea_id`),
  KEY `usuario_id` (`usuario_id`),
  CONSTRAINT `entregas_ibfk_1` FOREIGN KEY (`tarea_id`) REFERENCES `tareas` (`id`),
  CONSTRAINT `entregas_ibfk_2` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `entregas`
--

LOCK TABLES `entregas` WRITE;
/*!40000 ALTER TABLE `entregas` DISABLE KEYS */;
/*!40000 ALTER TABLE `entregas` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `entregas_modulo`
--

DROP TABLE IF EXISTS `entregas_modulo`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `entregas_modulo` (
  `id` int NOT NULL AUTO_INCREMENT,
  `estudiante_id` int NOT NULL,
  `modulo_id` int NOT NULL,
  `curso_id` int NOT NULL,
  `contenido_texto` text,
  `archivo_url` varchar(500) DEFAULT NULL,
  `contenido_json` json DEFAULT NULL,
  `estado` varchar(50) DEFAULT NULL,
  `calificacion` float DEFAULT NULL,
  `max_calificacion` float DEFAULT NULL,
  `retroalimentacion` text,
  `fecha_envio` datetime DEFAULT NULL,
  `fecha_revision` datetime DEFAULT NULL,
  `fecha_limite` datetime DEFAULT NULL,
  `intento_numero` int DEFAULT NULL,
  `es_reenvio` tinyint(1) DEFAULT NULL,
  `ip_envio` varchar(50) DEFAULT NULL,
  `user_agent` text,
  `tiempo_dedicado` int DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `estudiante_id` (`estudiante_id`),
  KEY `modulo_id` (`modulo_id`),
  KEY `curso_id` (`curso_id`),
  CONSTRAINT `entregas_modulo_ibfk_1` FOREIGN KEY (`estudiante_id`) REFERENCES `usuario` (`id`),
  CONSTRAINT `entregas_modulo_ibfk_2` FOREIGN KEY (`modulo_id`) REFERENCES `modulos` (`id`),
  CONSTRAINT `entregas_modulo_ibfk_3` FOREIGN KEY (`curso_id`) REFERENCES `curso` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `entregas_modulo`
--

LOCK TABLES `entregas_modulo` WRITE;
/*!40000 ALTER TABLE `entregas_modulo` DISABLE KEYS */;
/*!40000 ALTER TABLE `entregas_modulo` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `estados_conciencia_digital`
--

DROP TABLE IF EXISTS `estados_conciencia_digital`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `estados_conciencia_digital` (
  `id` int NOT NULL AUTO_INCREMENT,
  `nombre` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `codigo_color` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `intensidad_min` int DEFAULT '0',
  `intensidad_max` int DEFAULT '100',
  `descripcion` text COLLATE utf8mb4_unicode_ci,
  `efecto_particulas` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `velocidad_animacion` decimal(3,2) DEFAULT '1.00',
  `opacidad` decimal(3,2) DEFAULT '1.00',
  `activo` tinyint(1) DEFAULT '1',
  `fecha_creacion` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `nombre` (`nombre`),
  KEY `idx_nombre` (`nombre`),
  KEY `idx_activo` (`activo`)
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Estados de conciencia digital para avatares neuronales';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `estados_conciencia_digital`
--

LOCK TABLES `estados_conciencia_digital` WRITE;
/*!40000 ALTER TABLE `estados_conciencia_digital` DISABLE KEYS */;
INSERT INTO `estados_conciencia_digital` VALUES (1,'conciencia-plena','#4ECDC4',80,100,'Estado de máxima concentración y claridad mental - Ondas Gamma predominantes','particulas-orden',0.80,1.00,1,'2026-01-08 11:07:58');
INSERT INTO `estados_conciencia_digital` VALUES (2,'flujo-creativo','#FF6B6B',60,79,'Estado de flujo creativo y generación de ideas - Conexiones neuronales aleatorias','particulas-creativas',1.20,1.00,1,'2026-01-08 11:07:58');
INSERT INTO `estados_conciencia_digital` VALUES (3,'sueño-lucido','#45B7D1',40,59,'Estado entre el sueño y la vigilia, alta creatividad onírica','particulas-oniricas',0.60,1.00,1,'2026-01-08 11:07:58');
INSERT INTO `estados_conciencia_digital` VALUES (4,'hiperfoco','#96CEB4',90,100,'Estado de hiperconcentración en una sola tarea - Túnel cognitivo','particulas-laser',0.30,1.00,1,'2026-01-08 11:07:58');
INSERT INTO `estados_conciencia_digital` VALUES (5,'divergencia-cognitiva','#FECA57',70,89,'Estado de pensamiento divergente y conexiones inusuales','particulas-caoticas',1.50,1.00,1,'2026-01-08 11:07:58');
INSERT INTO `estados_conciencia_digital` VALUES (6,'meditacion-cuantica','#5F27CD',30,49,'Estado meditativo con percepción expandida de la realidad digital','particulas-cuanticas',0.40,1.00,1,'2026-01-08 11:07:58');
INSERT INTO `estados_conciencia_digital` VALUES (7,'activacion-neural','#FF9FF3',50,69,'Alta actividad neuronal y procesamiento rápido - Sobrecarga cognitiva','particulas-neurales',2.00,1.00,1,'2026-01-08 11:07:58');
INSERT INTO `estados_conciencia_digital` VALUES (8,'sincronizacion-hemisferica','#1DD1A1',85,95,'Sincronización perfecta entre hemisferios cerebrales - Estado de genio','particulas-armonicas',1.00,1.00,1,'2026-01-08 11:07:58');
INSERT INTO `estados_conciencia_digital` VALUES (9,'trance-digital','#7209B7',20,39,'Estado de trance inducido por la interacción digital profunda','particulas-psicodelicas',0.70,1.00,1,'2026-01-08 11:07:58');
INSERT INTO `estados_conciencia_digital` VALUES (10,'expansion-cuantica','#3A86FF',95,100,'Estado límite de expansión de conciencia cuántica','particulas-singularidad',0.20,1.00,1,'2026-01-08 11:07:58');
/*!40000 ALTER TABLE `estados_conciencia_digital` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `estudiantes`
--

DROP TABLE IF EXISTS `estudiantes`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `estudiantes` (
  `id` int NOT NULL AUTO_INCREMENT,
  `nombre` varchar(255) NOT NULL,
  `correo` varchar(255) DEFAULT NULL,
  `fecha_registro` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `correo` (`correo`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `estudiantes`
--

LOCK TABLES `estudiantes` WRITE;
/*!40000 ALTER TABLE `estudiantes` DISABLE KEYS */;
/*!40000 ALTER TABLE `estudiantes` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `evaluaciones`
--

DROP TABLE IF EXISTS `evaluaciones`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `evaluaciones` (
  `id` int NOT NULL AUTO_INCREMENT,
  `inscripcion_id` int DEFAULT NULL,
  `calificacion` decimal(5,2) DEFAULT NULL,
  `fecha_evaluacion` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `inscripcion_id` (`inscripcion_id`),
  CONSTRAINT `evaluaciones_ibfk_1` FOREIGN KEY (`inscripcion_id`) REFERENCES `inscripciones` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `evaluaciones`
--

LOCK TABLES `evaluaciones` WRITE;
/*!40000 ALTER TABLE `evaluaciones` DISABLE KEYS */;
/*!40000 ALTER TABLE `evaluaciones` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `evolucion_avatar_neural`
--

DROP TABLE IF EXISTS `evolucion_avatar_neural`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `evolucion_avatar_neural` (
  `id` int NOT NULL AUTO_INCREMENT,
  `usuario_id` int NOT NULL,
  `avatar_hash` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `nivel_evolucion` int DEFAULT '1',
  `experiencia_total` bigint DEFAULT '0',
  `puntos_conciencia` int DEFAULT '0',
  `puntos_creatividad` int DEFAULT '0',
  `puntos_logica` int DEFAULT '0',
  `puntos_intuicion` int DEFAULT '0',
  `mutaciones_desbloqueadas` json DEFAULT NULL COMMENT 'Mutaciones genéticas digitales activas',
  `habilidades_especiales` json DEFAULT NULL COMMENT 'Habilidades únicas desarrolladas',
  `transformaciones_logradas` json DEFAULT NULL COMMENT 'Transformaciones morfológicas alcanzadas',
  `ancestros_digitales` json DEFAULT NULL COMMENT 'Versiones anteriores del avatar',
  `lineas_temporales` json DEFAULT NULL COMMENT 'Lineas temporales exploradas',
  `realidades_visitadas` json DEFAULT NULL COMMENT 'Realidades digitales descubiertas',
  `estado_conciencia_id` int DEFAULT NULL,
  `bioma_digital` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT 'matrix-base',
  `frecuencia_resonancia` decimal(8,2) DEFAULT '432.00' COMMENT 'Frecuencia de resonancia Schumann personalizada',
  `fecha_nacimiento_digital` datetime DEFAULT CURRENT_TIMESTAMP,
  `ultima_evolucion` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `siguiente_evolucion` datetime DEFAULT NULL COMMENT 'Fecha estimada de próxima evolución',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_avatar_hash` (`avatar_hash`),
  UNIQUE KEY `uk_usuario` (`usuario_id`),
  KEY `idx_usuario` (`usuario_id`),
  KEY `idx_nivel_evolucion` (`nivel_evolucion`),
  KEY `idx_estado_conciencia` (`estado_conciencia_id`),
  KEY `idx_ultima_evolucion` (`ultima_evolucion`),
  CONSTRAINT `evolucion_avatar_neural_ibfk_1` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`id`) ON DELETE CASCADE,
  CONSTRAINT `evolucion_avatar_neural_ibfk_2` FOREIGN KEY (`estado_conciencia_id`) REFERENCES `estados_conciencia_digital` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Sistema de evolución neural para avatares cuánticos autoconscientes';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `evolucion_avatar_neural`
--

LOCK TABLES `evolucion_avatar_neural` WRITE;
/*!40000 ALTER TABLE `evolucion_avatar_neural` DISABLE KEYS */;
INSERT INTO `evolucion_avatar_neural` VALUES (1,1,'eafd0a368fa21275dc91a432ff8fd36ec58f1bf952eb676c03f2d36450017d35',5,15000,85,92,88,79,'[\"telepatia-digital\", \"precognicion-algoritmica\", \"telekinesis-codigo\"]','[\"generacion-hologramas\", \"manipulacion-datos-4d\", \"vision-multidimensional\"]',NULL,NULL,NULL,NULL,1,'neuro-matrix-alpha',528.00,'2026-01-08 11:08:26','2026-01-08 11:08:26',NULL);
/*!40000 ALTER TABLE `evolucion_avatar_neural` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `foro_mensajes`
--

DROP TABLE IF EXISTS `foro_mensajes`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `foro_mensajes` (
  `id` int NOT NULL AUTO_INCREMENT,
  `curso_id` int NOT NULL,
  `usuario_id` int NOT NULL,
  `padre_id` int DEFAULT NULL,
  `contenido` text NOT NULL,
  `fecha_creacion` datetime DEFAULT NULL,
  `fecha_edicion` datetime DEFAULT NULL,
  `editado` tinyint(1) DEFAULT NULL,
  `activo` tinyint(1) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `curso_id` (`curso_id`),
  KEY `usuario_id` (`usuario_id`),
  KEY `padre_id` (`padre_id`),
  CONSTRAINT `foro_mensajes_ibfk_1` FOREIGN KEY (`curso_id`) REFERENCES `curso` (`id`),
  CONSTRAINT `foro_mensajes_ibfk_2` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`id`),
  CONSTRAINT `foro_mensajes_ibfk_3` FOREIGN KEY (`padre_id`) REFERENCES `foro_mensajes` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `foro_mensajes`
--

LOCK TABLES `foro_mensajes` WRITE;
/*!40000 ALTER TABLE `foro_mensajes` DISABLE KEYS */;
/*!40000 ALTER TABLE `foro_mensajes` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `historial_perfil`
--

DROP TABLE IF EXISTS `historial_perfil`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `historial_perfil` (
  `id` int NOT NULL AUTO_INCREMENT,
  `usuario_id` int NOT NULL,
  `campo_modificado` varchar(50) DEFAULT NULL,
  `valor_anterior` text,
  `valor_nuevo` text,
  `ip_address` varchar(45) DEFAULT NULL,
  `user_agent` text,
  `fecha_cambio` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `usuario_id` (`usuario_id`),
  CONSTRAINT `historial_perfil_ibfk_1` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `historial_perfil`
--

LOCK TABLES `historial_perfil` WRITE;
/*!40000 ALTER TABLE `historial_perfil` DISABLE KEYS */;
/*!40000 ALTER TABLE `historial_perfil` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `inscripcion`
--

DROP TABLE IF EXISTS `inscripcion`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `inscripcion` (
  `id` int NOT NULL AUTO_INCREMENT,
  `usuario_id` int NOT NULL,
  `curso_id` int NOT NULL,
  `fecha_inscripcion` datetime DEFAULT NULL,
  `completado` tinyint(1) DEFAULT NULL,
  `progreso` int DEFAULT NULL,
  `fecha_completado` datetime DEFAULT NULL,
  `calificacion` float DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `unique_inscripcion` (`usuario_id`,`curso_id`),
  KEY `curso_id` (`curso_id`),
  CONSTRAINT `inscripcion_ibfk_1` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=54 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `inscripcion`
--

LOCK TABLES `inscripcion` WRITE;
/*!40000 ALTER TABLE `inscripcion` DISABLE KEYS */;
INSERT INTO `inscripcion` VALUES (39,1,18,'2025-12-26 16:51:28',1,100,'2025-12-26 16:51:41',NULL);
INSERT INTO `inscripcion` VALUES (40,19,18,'2025-12-26 19:19:08',1,100,'2025-12-27 16:57:12',NULL);
INSERT INTO `inscripcion` VALUES (41,1,19,'2025-12-27 02:21:06',1,100,'2025-12-27 02:21:29',NULL);
INSERT INTO `inscripcion` VALUES (42,19,19,'2025-12-27 16:53:14',0,0,NULL,NULL);
INSERT INTO `inscripcion` VALUES (43,1,20,'2025-12-27 17:05:36',1,100,'2025-12-29 14:18:22',NULL);
INSERT INTO `inscripcion` VALUES (44,1,21,'2025-12-29 19:51:23',1,100,'2025-12-29 15:41:35',NULL);
INSERT INTO `inscripcion` VALUES (45,2,19,'2025-12-30 13:31:56',1,100,'2025-12-30 12:01:53',NULL);
INSERT INTO `inscripcion` VALUES (46,2,20,'2025-12-30 17:05:23',0,0,NULL,NULL);
INSERT INTO `inscripcion` VALUES (47,2,18,'2025-12-30 17:06:05',0,0,NULL,NULL);
INSERT INTO `inscripcion` VALUES (48,1,23,'2025-12-30 23:42:15',0,100,NULL,NULL);
INSERT INTO `inscripcion` VALUES (49,1,24,'2026-01-02 23:06:10',0,100,NULL,NULL);
INSERT INTO `inscripcion` VALUES (50,2,24,'2026-01-08 13:42:23',0,0,NULL,NULL);
INSERT INTO `inscripcion` VALUES (51,1,26,'2026-01-08 20:53:12',0,0,NULL,NULL);
INSERT INTO `inscripcion` VALUES (52,1,27,'2026-01-13 14:15:49',0,100,NULL,NULL);
INSERT INTO `inscripcion` VALUES (53,2,27,'2026-01-13 16:44:18',0,0,NULL,NULL);
/*!40000 ALTER TABLE `inscripcion` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `inscripciones`
--

DROP TABLE IF EXISTS `inscripciones`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `inscripciones` (
  `id` int NOT NULL AUTO_INCREMENT,
  `curso_id` int DEFAULT NULL,
  `estudiante_id` int DEFAULT NULL,
  `fecha_inscripcion` datetime DEFAULT CURRENT_TIMESTAMP,
  `progreso` decimal(5,2) DEFAULT '0.00',
  `completado` tinyint(1) DEFAULT '0',
  `fecha_completado` datetime DEFAULT NULL,
  `ultimo_acceso` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `curso_id` (`curso_id`),
  KEY `estudiante_id` (`estudiante_id`),
  CONSTRAINT `inscripciones_ibfk_1` FOREIGN KEY (`curso_id`) REFERENCES `cursos` (`id`),
  CONSTRAINT `inscripciones_ibfk_2` FOREIGN KEY (`estudiante_id`) REFERENCES `estudiantes` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `inscripciones`
--

LOCK TABLES `inscripciones` WRITE;
/*!40000 ALTER TABLE `inscripciones` DISABLE KEYS */;
/*!40000 ALTER TABLE `inscripciones` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `intentos_quiz`
--

DROP TABLE IF EXISTS `intentos_quiz`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `intentos_quiz` (
  `id` int NOT NULL AUTO_INCREMENT,
  `quiz_id` int NOT NULL,
  `usuario_id` int NOT NULL,
  `numero_intento` int NOT NULL,
  `fecha_inicio` datetime DEFAULT CURRENT_TIMESTAMP,
  `fecha_fin` datetime DEFAULT NULL,
  `tiempo_utilizado` int DEFAULT NULL COMMENT 'En segundos',
  `estado` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT 'en_progreso',
  `calificacion` float DEFAULT NULL,
  `aprobado` tinyint(1) DEFAULT NULL,
  `respuestas` json DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `idx_quiz_usuario_intento` (`quiz_id`,`usuario_id`,`numero_intento`),
  KEY `idx_intentos_quiz_id` (`quiz_id`),
  KEY `idx_intentos_usuario_id` (`usuario_id`),
  KEY `idx_intentos_estado` (`estado`),
  KEY `idx_intentos_fecha_inicio` (`fecha_inicio`),
  KEY `idx_intentos_aprobado` (`aprobado`),
  CONSTRAINT `intentos_quiz_ibfk_1` FOREIGN KEY (`quiz_id`) REFERENCES `quizzes` (`id`) ON DELETE CASCADE,
  CONSTRAINT `intentos_quiz_ibfk_2` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `intentos_quiz`
--

LOCK TABLES `intentos_quiz` WRITE;
/*!40000 ALTER TABLE `intentos_quiz` DISABLE KEYS */;
/*!40000 ALTER TABLE `intentos_quiz` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `intents_bot`
--

DROP TABLE IF EXISTS `intents_bot`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `intents_bot` (
  `id` int NOT NULL AUTO_INCREMENT,
  `nombre` varchar(50) NOT NULL,
  `descripcion` text,
  `patrones` json DEFAULT NULL,
  `respuestas` json DEFAULT NULL,
  `requiere_datos` json DEFAULT NULL,
  `accion` varchar(50) DEFAULT NULL,
  `activo` tinyint(1) DEFAULT NULL,
  `prioridad` int DEFAULT NULL,
  `fecha_creacion` datetime DEFAULT NULL,
  `fecha_actualizacion` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `nombre` (`nombre`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `intents_bot`
--

LOCK TABLES `intents_bot` WRITE;
/*!40000 ALTER TABLE `intents_bot` DISABLE KEYS */;
/*!40000 ALTER TABLE `intents_bot` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `leads`
--

DROP TABLE IF EXISTS `leads`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `leads` (
  `id` int NOT NULL AUTO_INCREMENT,
  `nombre` varchar(100) NOT NULL,
  `email` varchar(120) DEFAULT NULL,
  `telefono` varchar(20) DEFAULT NULL,
  `whatsapp` varchar(20) DEFAULT NULL,
  `origen` varchar(50) DEFAULT NULL,
  `utm_source` varchar(100) DEFAULT NULL,
  `utm_campaign` varchar(100) DEFAULT NULL,
  `pagina_origen` varchar(200) DEFAULT NULL,
  `estado` varchar(20) DEFAULT NULL,
  `lead_score` int DEFAULT NULL,
  `temperatura` varchar(10) DEFAULT NULL,
  `curso_interes_id` int DEFAULT NULL,
  `modalidad_interes` varchar(50) DEFAULT NULL,
  `presupuesto_estimado` float DEFAULT NULL,
  `asignado_a` int DEFAULT NULL,
  `prioridad` varchar(10) DEFAULT NULL,
  `notas` text,
  `preferencia_contacto` varchar(20) DEFAULT NULL,
  `mejor_horario` varchar(50) DEFAULT NULL,
  `fecha_creacion` datetime DEFAULT NULL,
  `fecha_ultimo_contacto` datetime DEFAULT NULL,
  `fecha_proxima_accion` datetime DEFAULT NULL,
  `fecha_conversion` datetime DEFAULT NULL,
  `usuario_convertido_id` int DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `curso_interes_id` (`curso_interes_id`),
  KEY `asignado_a` (`asignado_a`),
  KEY `usuario_convertido_id` (`usuario_convertido_id`),
  KEY `ix_leads_email` (`email`),
  CONSTRAINT `leads_ibfk_1` FOREIGN KEY (`curso_interes_id`) REFERENCES `curso` (`id`),
  CONSTRAINT `leads_ibfk_2` FOREIGN KEY (`asignado_a`) REFERENCES `usuario` (`id`),
  CONSTRAINT `leads_ibfk_3` FOREIGN KEY (`usuario_convertido_id`) REFERENCES `usuario` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `leads`
--

LOCK TABLES `leads` WRITE;
/*!40000 ALTER TABLE `leads` DISABLE KEYS */;
/*!40000 ALTER TABLE `leads` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `modulos`
--

DROP TABLE IF EXISTS `modulos`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `modulos` (
  `id` int NOT NULL AUTO_INCREMENT,
  `curso_id` int NOT NULL,
  `titulo` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL,
  `descripcion` text COLLATE utf8mb4_unicode_ci,
  `orden` int DEFAULT '1',
  `contenido_url` varchar(500) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `video_url` varchar(500) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `duracion_minutos` int DEFAULT '0',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `tipo_contenido` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT 'video',
  `activo` tinyint(1) DEFAULT '1',
  `requiere_suscripcion` tinyint(1) DEFAULT '0',
  `es_gratuito` tinyint(1) DEFAULT '1',
  `orden_desbloqueo` int DEFAULT '0',
  PRIMARY KEY (`id`),
  KEY `idx_curso_orden` (`curso_id`,`orden`),
  KEY `idx_modulos_desbloqueo` (`curso_id`,`orden_desbloqueo`,`requiere_suscripcion`),
  CONSTRAINT `modulo_ibfk_1` FOREIGN KEY (`curso_id`) REFERENCES `cursos` (`id`) ON DELETE CASCADE,
  CONSTRAINT `modulos_ibfk_1` FOREIGN KEY (`curso_id`) REFERENCES `cursos` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=100 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `modulos`
--

LOCK TABLES `modulos` WRITE;
/*!40000 ALTER TABLE `modulos` DISABLE KEYS */;
INSERT INTO `modulos` VALUES (79,18,'prueba julian 23 dicwfdwef','sadsadsadasss',1,'https://www.youtube.com/watch?v=UAWe_GBPxbg&t=21s',NULL,22,'2025-12-26 16:50:59','2026-01-05 13:30:00','video',1,0,1,0);
INSERT INTO `modulos` VALUES (80,18,'prueba julian 23 dicwfdwef','Y SUBE Y SUBE DE IVAN DONASOL',2,'https://www.youtube.com/watch?v=E_NNkZEjV8k&list=RDE_NNkZEjV8k&start_radio=1&rv=i1a5tsZ752o',NULL,22,'2025-12-26 21:22:33','2025-12-26 21:22:33','video',1,0,1,0);
INSERT INTO `modulos` VALUES (82,19,'prueba julian 23 dicwfdwef','saijndijassjidnasidjk',1,'https://www.youtube.com/watch?v=E_NNkZEjV8k&list=RDE_NNkZEjV8k&start_radio=1&rv=i1a5tsZ752o',NULL,22,'2025-12-27 02:17:18','2025-12-27 02:17:18','video',1,0,1,0);
INSERT INTO `modulos` VALUES (83,19,'prueba julian 23 dicwfdwef','saijndijassjidnasidjk',2,'https://www.youtube.com/watch?v=E_NNkZEjV8k&list=RDE_NNkZEjV8k&start_radio=1&rv=i1a5tsZ752o',NULL,22,'2025-12-27 02:17:21','2025-12-27 02:17:21','video',1,0,1,0);
INSERT INTO `modulos` VALUES (84,20,'prueba julian 23 dicwfdwef','pruebaaa',1,'https://www.youtube.com/watch?v=E_NNkZEjV8k&list=RDE_NNkZEjV8k&start_radio=1&rv=i1a5tsZ752o',NULL,22,'2025-12-27 17:03:42','2025-12-27 17:03:42','video',1,0,1,0);
INSERT INTO `modulos` VALUES (86,21,'modulo de aprendizaje para la creacion de paginas weeb ejemplo','en este modulo se encontrar un recurso que permitirá dar solución a la actividad propuesta por sel docente julian camilo modelo vista controlador',1,'https://www.youtube.com/watch?v=PugGHL_IbLU',NULL,22,'2025-12-29 19:47:56','2025-12-29 20:36:36','video',1,0,1,0);
INSERT INTO `modulos` VALUES (88,21,'modulo de aprendizaje para la creacion de paginas weeb ejemplo','modelo vista controlador',2,'https://www.youtube.com/watch?v=PugGHL_IbLU',NULL,22,'2025-12-29 19:48:31','2025-12-29 19:50:32','video',1,0,1,0);
INSERT INTO `modulos` VALUES (89,18,'prueba juliansssss 23 dicwfdwefsadasdsad','sadasdsad',3,'https://www.youtube.com/watch?v=UAWe_GBPxbg&t=21s',NULL,22,'2026-01-05 14:24:04','2026-01-05 14:24:04','video',1,0,1,0);
INSERT INTO `modulos` VALUES (90,20,'prueba dos para este','sadasdsadsadsadsadsad',2,'https://www.youtube.com/watch?v=E_NNkZEjV8k&list=RDE_NNkZEjV8k&start_radio=1&rv=i1a5tsZ752o',NULL,55,'2026-01-06 14:29:50','2026-01-06 14:29:50','video',1,0,1,0);
INSERT INTO `modulos` VALUES (96,23,'sadsadasdsadasd','sadsadsadsa',1,'https://www.youtube.com/watch?v=E_NNkZEjV8k&list=RDE_NNkZEjV8k&start_radio=1&rv=i1a5tsZ752o',NULL,55,'2026-01-06 20:46:07','2026-01-06 20:46:07','video',1,0,1,0);
INSERT INTO `modulos` VALUES (97,24,'sadsadasdsadasd','fdfsdfsdf',1,'https://www.youtube.com/watch?v=E_NNkZEjV8k&list=RDE_NNkZEjV8k&start_radio=1&rv=i1a5tsZ752o',NULL,55,'2026-01-08 13:43:28','2026-01-08 13:43:28','video',1,0,1,0);
INSERT INTO `modulos` VALUES (98,26,'sadsadasdsadasd','sdasdsadsadsadsad',1,'https://www.youtube.com/watch?v=E_NNkZEjV8k&list=RDE_NNkZEjV8k&start_radio=1&rv=i1a5tsZ752o',NULL,55,'2026-01-08 20:52:58','2026-01-08 20:52:58','video',1,0,1,0);
INSERT INTO `modulos` VALUES (99,27,'Bienvenidos al curso de ciberseguridad y Hacking Ético desde cero, donde aprenderemos los fundamentos del hacking y practicaremos con las herramientas y vulnerabilidades más conocidas.','Bienvenidos al curso de ciberseguridad y Hacking Ético desde cero, donde aprenderemos los fundamentos del hacking y practicaremos con las herramientas y vulnerabilidades más conocidas.',1,'https://youtu.be/ZDvxqqSoyZs?si=-K8tJjW8paHOyS4Z',NULL,11,'2026-01-13 14:14:44','2026-01-13 14:14:44','video',1,0,1,0);
/*!40000 ALTER TABLE `modulos` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `notificaciones`
--

DROP TABLE IF EXISTS `notificaciones`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `notificaciones` (
  `id` int NOT NULL AUTO_INCREMENT,
  `usuario_id` int NOT NULL,
  `tipo` varchar(50) NOT NULL,
  `titulo` varchar(200) NOT NULL,
  `contenido` text NOT NULL,
  `datos` json DEFAULT NULL,
  `leida` tinyint(1) DEFAULT NULL,
  `fecha_creacion` datetime DEFAULT NULL,
  `fecha_leida` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `usuario_id` (`usuario_id`),
  CONSTRAINT `notificaciones_ibfk_1` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `notificaciones`
--

LOCK TABLES `notificaciones` WRITE;
/*!40000 ALTER TABLE `notificaciones` DISABLE KEYS */;
/*!40000 ALTER TABLE `notificaciones` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `opciones_pregunta`
--

DROP TABLE IF EXISTS `opciones_pregunta`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `opciones_pregunta` (
  `id` int NOT NULL AUTO_INCREMENT,
  `pregunta_id` int NOT NULL,
  `texto` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `es_correcta` tinyint(1) DEFAULT '0',
  `orden` int DEFAULT '0',
  `retroalimentacion` text COLLATE utf8mb4_unicode_ci,
  PRIMARY KEY (`id`),
  KEY `idx_opciones_pregunta_id` (`pregunta_id`),
  KEY `idx_opciones_es_correcta` (`es_correcta`),
  KEY `idx_opciones_orden` (`orden`),
  CONSTRAINT `opciones_pregunta_ibfk_1` FOREIGN KEY (`pregunta_id`) REFERENCES `preguntas_quiz` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=19 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `opciones_pregunta`
--

LOCK TABLES `opciones_pregunta` WRITE;
/*!40000 ALTER TABLE `opciones_pregunta` DISABLE KEYS */;
INSERT INTO `opciones_pregunta` VALUES (11,7,'dadsfsfsdf',0,0,'');
INSERT INTO `opciones_pregunta` VALUES (12,7,'julian ',1,0,'');
INSERT INTO `opciones_pregunta` VALUES (13,7,'sdfsdfsdfsdf',0,0,'');
INSERT INTO `opciones_pregunta` VALUES (14,8,'julian',1,0,'');
INSERT INTO `opciones_pregunta` VALUES (15,8,'martinez',0,0,'');
INSERT INTO `opciones_pregunta` VALUES (16,9,'PYTHON',1,0,NULL);
INSERT INTO `opciones_pregunta` VALUES (17,9,'java',0,0,NULL);
INSERT INTO `opciones_pregunta` VALUES (18,9,'c++',0,0,NULL);
/*!40000 ALTER TABLE `opciones_pregunta` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `oportunidades`
--

DROP TABLE IF EXISTS `oportunidades`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `oportunidades` (
  `id` int NOT NULL AUTO_INCREMENT,
  `titulo` varchar(200) NOT NULL,
  `lead_id` int DEFAULT NULL,
  `usuario_id` int DEFAULT NULL,
  `curso_id` int DEFAULT NULL,
  `pipeline_estado_id` int DEFAULT NULL,
  `valor_estimado` float DEFAULT NULL,
  `probabilidad` int DEFAULT NULL,
  `tipo_suscripcion` varchar(50) DEFAULT NULL,
  `periodo` varchar(20) DEFAULT NULL,
  `fecha_creacion` datetime DEFAULT NULL,
  `fecha_cierre_estimada` datetime DEFAULT NULL,
  `fecha_cierre_real` datetime DEFAULT NULL,
  `asignado_a` int DEFAULT NULL,
  `notas` text,
  `motivo_perdida` varchar(200) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `lead_id` (`lead_id`),
  KEY `usuario_id` (`usuario_id`),
  KEY `curso_id` (`curso_id`),
  KEY `pipeline_estado_id` (`pipeline_estado_id`),
  KEY `asignado_a` (`asignado_a`),
  CONSTRAINT `oportunidades_ibfk_1` FOREIGN KEY (`lead_id`) REFERENCES `leads` (`id`),
  CONSTRAINT `oportunidades_ibfk_2` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`id`),
  CONSTRAINT `oportunidades_ibfk_3` FOREIGN KEY (`curso_id`) REFERENCES `curso` (`id`),
  CONSTRAINT `oportunidades_ibfk_4` FOREIGN KEY (`pipeline_estado_id`) REFERENCES `pipeline_estados` (`id`),
  CONSTRAINT `oportunidades_ibfk_5` FOREIGN KEY (`asignado_a`) REFERENCES `usuario` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `oportunidades`
--

LOCK TABLES `oportunidades` WRITE;
/*!40000 ALTER TABLE `oportunidades` DISABLE KEYS */;
/*!40000 ALTER TABLE `oportunidades` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `orden_pago`
--

DROP TABLE IF EXISTS `orden_pago`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `orden_pago` (
  `id` int NOT NULL AUTO_INCREMENT,
  `order_id` varchar(100) NOT NULL,
  `usuario_id` int NOT NULL,
  `plan` varchar(50) NOT NULL,
  `period` varchar(20) NOT NULL,
  `amount` int NOT NULL,
  `status` varchar(20) DEFAULT NULL,
  `transaction_id` varchar(100) DEFAULT NULL,
  `signature` varchar(255) DEFAULT NULL,
  `payment_method` varchar(50) DEFAULT NULL,
  `created_at` datetime NOT NULL,
  `payment_date` datetime DEFAULT NULL,
  `updated_at` datetime DEFAULT NULL,
  `extra_data` text,
  PRIMARY KEY (`id`),
  UNIQUE KEY `ix_orden_pago_order_id` (`order_id`),
  KEY `usuario_id` (`usuario_id`),
  CONSTRAINT `orden_pago_ibfk_1` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=30 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `orden_pago`
--

LOCK TABLES `orden_pago` WRITE;
/*!40000 ALTER TABLE `orden_pago` DISABLE KEYS */;
INSERT INTO `orden_pago` VALUES (1,'ORD-2-F5E14D4B0A744803',2,'basico','mensual',100000,'pending',NULL,'dd2de84c2043c3bd528a50414b88ee647dca746710672c612626f4b1cfaf28d5',NULL,'2025-12-03 20:59:17',NULL,'2025-12-03 20:59:17',NULL);
INSERT INTO `orden_pago` VALUES (2,'ORD-2-ECDEE7E97011FFC1',2,'continuada','mensual',250000,'pending',NULL,'3a9fa30cd0c5a72d466b2339156dabf19aebcf517aaa2a4e7b9826e4e2e42717',NULL,'2025-12-03 20:59:39',NULL,'2025-12-03 20:59:39',NULL);
INSERT INTO `orden_pago` VALUES (3,'ORD-2-811390FD404AF161',2,'continuada','mensual',250000,'pending',NULL,'bd7080a1ffe629f58df3566afd67eeb00d2e90d4829f2bf9233914f610858452',NULL,'2025-12-03 21:02:20',NULL,'2025-12-03 21:02:20',NULL);
INSERT INTO `orden_pago` VALUES (4,'ORD-1-A0E9FEA35C54C6C2',1,'homologable','mensual',400000,'approved','TRX-MOODLE-20251223083047','37004cd4c34156b67408a2ca3aeed415bd8d8c162d0a7de900266552057f5fe8',NULL,'2025-12-03 21:24:20','2025-12-23 13:30:50','2025-12-23 13:30:50',NULL);
INSERT INTO `orden_pago` VALUES (5,'ORD-1-A7B4933875F0',1,'basico','mensual',100000,'pending',NULL,'4726409bfe6703724428d901335551788ed2f4c48df60941bfedf5af785dce41',NULL,'2025-12-03 22:01:14',NULL,'2025-12-03 22:01:14',NULL);
INSERT INTO `orden_pago` VALUES (6,'ORD-1-87B4C33890FD',1,'basico','mensual',100000,'pending',NULL,'a819627340d8b4195582d50222d4740f1227256f339adcae813169540085da9e',NULL,'2025-12-04 12:59:11',NULL,'2025-12-04 12:59:11',NULL);
INSERT INTO `orden_pago` VALUES (7,'ORD-1-7E8F12C07075',1,'idiomas','mensual',400000,'approved','TRX-MOODLE-20251204143855','102fd820890c43e4efc9ccd742ed1c29cd0416373b830a9343ab18cf7b2715ea',NULL,'2025-12-04 13:02:16','2025-12-04 19:38:58','2025-12-04 19:38:58',NULL);
INSERT INTO `orden_pago` VALUES (8,'ORD-1-C8CA6DE9F2BE',1,'basico','mensual',100000,'pending',NULL,'2543b6aadd322d303df172716e913590bad3c865cb39e309262bacd40cff4619',NULL,'2025-12-04 13:03:03',NULL,'2025-12-04 13:03:03',NULL);
INSERT INTO `orden_pago` VALUES (9,'ORD-2-767964339769',2,'basico','mensual',100000,'pending',NULL,'1d9c8391d8001729af99d6d71e39f24d1425ad3176c2a57c3aea14103a9eb0ac',NULL,'2025-12-04 13:13:55',NULL,'2025-12-04 13:13:55',NULL);
INSERT INTO `orden_pago` VALUES (10,'ORD-2-66AB0AA4658F',2,'basico','semestral',540000,'pending',NULL,'1f278052b11033f2c7a915ef029ef990f82b1013bdcca2241f205f91e4af8a4d',NULL,'2025-12-04 13:16:57',NULL,'2025-12-04 13:16:57',NULL);
INSERT INTO `orden_pago` VALUES (11,'ORD-2-05ACD77D36A3',2,'idiomas','anual',3840000,'pending',NULL,'ccefbb18478df2951e76f50d025b6a067afc6d2d17277d0e6e0a9a5cee9a2b7d',NULL,'2025-12-04 14:12:10',NULL,'2025-12-04 14:12:10',NULL);
INSERT INTO `orden_pago` VALUES (12,'ORD-1-E4CFB6FDADBB',1,'basico','mensual',100000,'pending',NULL,'46ef4e2f076291ec32a4b31a0ff831f30ed04fada72f50e5b447d8737bbb5999',NULL,'2025-12-04 19:06:28',NULL,'2025-12-04 19:06:28',NULL);
INSERT INTO `orden_pago` VALUES (13,'ORD-1-A3353B4CDA27',1,'basico','mensual',100000,'approved','TRX-MOODLE-20251204143456','9a794855c22742f694150047a31ddfd5d8da498e77b25dca2869c0d9b18599e9',NULL,'2025-12-04 19:23:28','2025-12-04 19:34:58','2025-12-04 19:34:58',NULL);
INSERT INTO `orden_pago` VALUES (14,'ORD-2-F6AD924DB102C342',2,'idiomas','anual',3840000,'approved','TRX-MOODLE-20251204144121','ddcd4236fce1f2b758d2501045e5578b1d5d63f682375305cd77b276162a8aac',NULL,'2025-12-04 19:40:54','2025-12-04 19:41:23','2025-12-04 19:41:23',NULL);
INSERT INTO `orden_pago` VALUES (15,'ORD-5-949E41D1C2D9990A',5,'basico','anual',960000,'approved','TRX-MOODLE-20251204155733','d33c33188dc19d2201447d50dd0862b91d0fbf3d8d1c39030d44ae209a372ef4',NULL,'2025-12-04 20:56:11','2025-12-04 20:57:35','2025-12-04 20:57:35',NULL);
INSERT INTO `orden_pago` VALUES (16,'ORD-17-DEA77C9F8E8738EE',17,'basico','mensual',100000,'approved','TRX-MOODLE-20251206121411','bf700c82cdc0cc056aaeb19badd30ae0f4e8976ef45c9826411797eb22f71119',NULL,'2025-12-06 17:12:21','2025-12-06 17:14:14','2025-12-06 17:14:14',NULL);
INSERT INTO `orden_pago` VALUES (17,'ORD-1-7DD1723824BE54DF',1,'idiomas','mensual',400000,'approved','TRX-MOODLE-20251210082341','d18d5f03134b0b7b2b8b88bc59b9590e0c7034dd474e169185771a3586022322',NULL,'2025-12-09 18:09:26','2025-12-10 13:23:44','2025-12-10 13:23:44',NULL);
INSERT INTO `orden_pago` VALUES (18,'ORD-18-BC6FA4092C2C041D',18,'idiomas','anual',3840000,'approved','TRX-MOODLE-20251209153634','06ee4f0a9bb12d36fc2d3e752e32d5e8196740d3afe0bf707b10e44515cce036',NULL,'2025-12-09 20:35:40','2025-12-09 20:36:36','2025-12-09 20:36:36',NULL);
INSERT INTO `orden_pago` VALUES (19,'ORD-19-B3593C95B5355C17',19,'idiomas','anual',3840000,'approved','TRX-MOODLE-20251210090708','50d2949b0adfa173e48a6b46565da6f0a22ae6f0528dcffd928aa297e463397c',NULL,'2025-12-10 14:06:14','2025-12-10 14:07:11','2025-12-10 14:07:11',NULL);
INSERT INTO `orden_pago` VALUES (20,'ORD-1-AD5F8792B8CB6924',1,'basico','mensual',100000,'approved','TRX-MOODLE-20251212091949','4a04df4ab55502d79aff75191cbf581296da7e19fd0f3c6671479edcf46e29a2',NULL,'2025-12-11 20:29:30','2025-12-12 14:19:52','2025-12-12 14:19:52',NULL);
INSERT INTO `orden_pago` VALUES (21,'ORD-1-80DE1E9EFB07AB4D',1,'basico','mensual',100000,'approved','TRX-MOODLE-20251212092038','3de7eb57311468f06054ae2e8514a3f6ab824d2082ff17503e323951f6587f94',NULL,'2025-12-11 22:47:02','2025-12-12 14:20:40','2025-12-12 14:20:40',NULL);
INSERT INTO `orden_pago` VALUES (22,'ORD-20-BBA7B5BC24F3F791',20,'homologable','anual',3840000,'approved','TRX-MOODLE-20251212104305','dc9ed3d829cc5bc91a528221f832247709e04a85bb1b5adb5407a926942dc7f5',NULL,'2025-12-12 15:42:38','2025-12-12 15:43:07','2025-12-12 15:43:07',NULL);
INSERT INTO `orden_pago` VALUES (23,'ORD-21-7F9EB25AB184E243',21,'idiomas','semestral',2160000,'approved','TRX-MOODLE-20251213101512','a323b70369bc49da53a9c4a3b8027de830ce423eaf3749338b4b2a3df06735a7',NULL,'2025-12-13 15:14:28','2025-12-13 15:15:15','2025-12-13 15:15:15',NULL);
INSERT INTO `orden_pago` VALUES (24,'ORD-1-02B83DF828EBCC7E',1,'continuada','mensual',250000,'approved','TRX-MOODLE-20251213151859','5513c1bf29b713b514b5b65d0d9f8946ec2b20582cac131dff81e616aa94f401',NULL,'2025-12-13 20:17:43','2025-12-13 20:19:02','2025-12-13 20:19:02',NULL);
INSERT INTO `orden_pago` VALUES (25,'ORD-1-3D00504D16677B3F',1,'basico','semestral',540000,'approved','TRX-MOODLE-20251218193449','8dc8b890870ad293359fe146b886f15983bcd042fa10d842fad34664ea54a523',NULL,'2025-12-19 00:33:05','2025-12-19 00:34:52','2025-12-19 00:34:52',NULL);
INSERT INTO `orden_pago` VALUES (26,'ORD-1-36F77C1AFE9F2A94',1,'basico','mensual',100000,'approved','TRX-MOODLE-20251223095527','b9a0ae96f7673395fffc05702bafa0ca409593d09f738049c979d686102a1957',NULL,'2025-12-19 01:46:33','2025-12-23 14:55:30','2025-12-23 14:55:30',NULL);
INSERT INTO `orden_pago` VALUES (27,'ORD-1-C6F1BD5CF883A3CD',1,'homologable','mensual',400000,'pending',NULL,'41c8a2a99b7389917ce698702e1b2a3b45e6acc41b19e5747d11c54a0260b0b9',NULL,'2025-12-26 14:53:03',NULL,'2025-12-26 14:53:03',NULL);
INSERT INTO `orden_pago` VALUES (28,'ORD-1-3B2F959D073824DE',1,'basico','anual',960000,'approved','TRX-MOODLE-20251230184641','b1934ed8bf3b8bd0a10d00b962a211db661d1996ae200214aabafcdd26cd7bce',NULL,'2025-12-30 23:44:27','2025-12-30 23:46:43','2025-12-30 23:46:43',NULL);
INSERT INTO `orden_pago` VALUES (29,'ORD-1-803266B094483AE2',1,'basico','mensual',100000,'approved','TRX-MOODLE-20260113133913','8d073463302dfe54740476cbc8a7ceaf80930db22ff777c46881f77a26699795',NULL,'2026-01-13 18:38:13','2026-01-13 18:39:16','2026-01-13 18:39:16',NULL);
/*!40000 ALTER TABLE `orden_pago` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `pago`
--

DROP TABLE IF EXISTS `pago`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `pago` (
  `id` int NOT NULL AUTO_INCREMENT,
  `usuario_id` int NOT NULL,
  `tipo_suscripcion` varchar(50) NOT NULL,
  `periodo` varchar(20) NOT NULL,
  `monto` float NOT NULL,
  `metodo_pago` varchar(50) DEFAULT NULL,
  `referencia_pago` varchar(100) NOT NULL,
  `estado` varchar(20) DEFAULT NULL,
  `fecha_pago` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `referencia_pago` (`referencia_pago`),
  KEY `usuario_id` (`usuario_id`),
  CONSTRAINT `pago_ibfk_1` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `pago`
--

LOCK TABLES `pago` WRITE;
/*!40000 ALTER TABLE `pago` DISABLE KEYS */;
INSERT INTO `pago` VALUES (1,6,'basica','2025-12',100000,NULL,'REF-1001','aprobado','2025-12-06 10:27:16');
INSERT INTO `pago` VALUES (2,7,'continuada','2025-12',200000,NULL,'REF-1002','pendiente','2025-12-06 10:27:16');
INSERT INTO `pago` VALUES (3,8,'basica','2025-12',100000,NULL,'REF-1003','rechazado','2025-12-06 10:27:16');
/*!40000 ALTER TABLE `pago` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `patrones_aprendizaje_avatar`
--

DROP TABLE IF EXISTS `patrones_aprendizaje_avatar`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `patrones_aprendizaje_avatar` (
  `id` int NOT NULL AUTO_INCREMENT,
  `usuario_id` int NOT NULL,
  `patron_lectura` decimal(5,2) DEFAULT '0.00',
  `patron_escritura` decimal(5,2) DEFAULT '0.00',
  `patron_programacion` decimal(5,2) DEFAULT '0.00',
  `patron_diseno` decimal(5,2) DEFAULT '0.00',
  `patron_investigacion` decimal(5,2) DEFAULT '0.00',
  `patron_colaboracion` decimal(5,2) DEFAULT '0.00',
  `patron_gaming` decimal(5,2) DEFAULT '0.00',
  `patron_creativo` decimal(5,2) DEFAULT '0.00',
  `horario_activo` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT 'matutino, vespertino, nocturno, mixto',
  `dias_activos` json DEFAULT NULL COMMENT 'Días de mayor actividad',
  `velocidad_aprendizaje` decimal(5,2) DEFAULT '1.00' COMMENT 'Factor de velocidad de aprendizaje',
  `retencion_conocimiento` decimal(5,2) DEFAULT '0.70' COMMENT 'Porcentaje de retención',
  `temas_favoritos` json DEFAULT NULL,
  `formato_preferido` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT 'visual, auditivo, kinestesico, mixto',
  `estilo_aprendizaje` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT 'secuencial, global, reflexivo, activo',
  `umbral_atencion` int DEFAULT '45' COMMENT 'Minutos de atención sostenida',
  `nivel_frustracion` decimal(5,2) DEFAULT '0.00' COMMENT 'Nivel de frustración detectado',
  `satisfaccion_aprendizaje` decimal(5,2) DEFAULT '0.00' COMMENT 'Satisfacción con el aprendizaje',
  `coeficiente_curiosidad` decimal(5,2) DEFAULT '0.50' COMMENT 'Nivel de curiosidad intrínseca',
  `ultima_actualizacion` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `fecha_creacion` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_usuario` (`usuario_id`),
  KEY `idx_usuario` (`usuario_id`),
  KEY `idx_ultima_actualizacion` (`ultima_actualizacion`),
  KEY `idx_velocidad_aprendizaje` (`velocidad_aprendizaje`),
  KEY `idx_estilo_aprendizaje` (`estilo_aprendizaje`),
  CONSTRAINT `patrones_aprendizaje_avatar_ibfk_1` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Patrones de aprendizaje únicos detectados para personalización de avatar neuronal';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `patrones_aprendizaje_avatar`
--

LOCK TABLES `patrones_aprendizaje_avatar` WRITE;
/*!40000 ALTER TABLE `patrones_aprendizaje_avatar` DISABLE KEYS */;
INSERT INTO `patrones_aprendizaje_avatar` VALUES (1,1,85.50,92.30,95.70,78.90,88.20,75.40,45.60,91.80,'nocturno','[\"lunes\", \"martes\", \"miercoles\", \"jueves\", \"viernes\"]',1.80,0.92,'[\"IA\", \"Cuántica\", \"Neurociencia\", \"Futurismo\", \"Criptografía\"]','visual','global',120,12.50,94.30,0.97,'2026-01-08 11:08:26','2026-01-08 11:08:26');
/*!40000 ALTER TABLE `patrones_aprendizaje_avatar` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `perfil_usuario`
--

DROP TABLE IF EXISTS `perfil_usuario`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `perfil_usuario` (
  `id` int NOT NULL AUTO_INCREMENT,
  `usuario_id` int NOT NULL,
  `telefono` varchar(20) DEFAULT NULL,
  `fecha_nacimiento` date DEFAULT NULL,
  `ubicacion` varchar(150) DEFAULT NULL,
  `biografia` text,
  `avatar_url` varchar(500) DEFAULT NULL,
  `avatar_data` json DEFAULT NULL,
  `intereses` json DEFAULT NULL,
  `tema_preferido` varchar(50) DEFAULT NULL,
  `idioma` varchar(10) DEFAULT NULL,
  `fecha_creacion` datetime DEFAULT NULL,
  `ultima_actualizacion` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `usuario_id` (`usuario_id`),
  CONSTRAINT `perfil_usuario_ibfk_1` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `perfil_usuario`
--

LOCK TABLES `perfil_usuario` WRITE;
/*!40000 ALTER TABLE `perfil_usuario` DISABLE KEYS */;
/*!40000 ALTER TABLE `perfil_usuario` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `pipeline_estados`
--

DROP TABLE IF EXISTS `pipeline_estados`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `pipeline_estados` (
  `id` int NOT NULL AUTO_INCREMENT,
  `nombre` varchar(100) NOT NULL,
  `descripcion` text,
  `orden` int DEFAULT NULL,
  `color` varchar(7) DEFAULT NULL,
  `es_final` tinyint(1) DEFAULT NULL,
  `tipo_final` varchar(20) DEFAULT NULL,
  `activo` tinyint(1) DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `pipeline_estados`
--

LOCK TABLES `pipeline_estados` WRITE;
/*!40000 ALTER TABLE `pipeline_estados` DISABLE KEYS */;
/*!40000 ALTER TABLE `pipeline_estados` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `preguntas_quiz`
--

DROP TABLE IF EXISTS `preguntas_quiz`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `preguntas_quiz` (
  `id` int NOT NULL AUTO_INCREMENT,
  `quiz_id` int NOT NULL,
  `tipo` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'opcion_unica',
  `texto` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `descripcion` text COLLATE utf8mb4_unicode_ci,
  `puntuacion` float DEFAULT '1',
  `orden` int DEFAULT '0',
  `retroalimentacion` text COLLATE utf8mb4_unicode_ci,
  `activa` tinyint(1) DEFAULT '1',
  `fecha_creacion` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_preguntas_quiz_id` (`quiz_id`),
  KEY `idx_preguntas_tipo` (`tipo`),
  KEY `idx_preguntas_activa` (`activa`),
  KEY `idx_preguntas_orden` (`orden`),
  CONSTRAINT `preguntas_quiz_ibfk_1` FOREIGN KEY (`quiz_id`) REFERENCES `quizzes` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=10 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `preguntas_quiz`
--

LOCK TABLES `preguntas_quiz` WRITE;
/*!40000 ALTER TABLE `preguntas_quiz` DISABLE KEYS */;
INSERT INTO `preguntas_quiz` VALUES (7,4,'opcion_multiple','como se llama julian','',1,0,'',1,'2025-12-26 17:36:19');
INSERT INTO `preguntas_quiz` VALUES (8,5,'opcion_multiple','cual es el nombre de julian','',1,0,'',1,'2025-12-29 20:52:55');
INSERT INTO `preguntas_quiz` VALUES (9,6,'opcion_multiple','CUAL ES EL MEJOR LENGUAJHE DE PROGRAMACIÒN',NULL,1,0,NULL,1,'2025-12-30 20:04:50');
/*!40000 ALTER TABLE `preguntas_quiz` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `progreso_modulo`
--

DROP TABLE IF EXISTS `progreso_modulo`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `progreso_modulo` (
  `id` int NOT NULL AUTO_INCREMENT,
  `usuario_id` int NOT NULL,
  `curso_id` int NOT NULL,
  `modulo_id` int NOT NULL,
  `completado` tinyint(1) DEFAULT NULL,
  `fecha_completado` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `usuario_id` (`usuario_id`),
  KEY `curso_id` (`curso_id`),
  KEY `modulo_id` (`modulo_id`),
  CONSTRAINT `progreso_modulo_ibfk_1` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`id`),
  CONSTRAINT `progreso_modulo_ibfk_2` FOREIGN KEY (`curso_id`) REFERENCES `curso` (`id`),
  CONSTRAINT `progreso_modulo_ibfk_3` FOREIGN KEY (`modulo_id`) REFERENCES `modulos` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=15 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `progreso_modulo`
--

LOCK TABLES `progreso_modulo` WRITE;
/*!40000 ALTER TABLE `progreso_modulo` DISABLE KEYS */;
INSERT INTO `progreso_modulo` VALUES (1,1,20,84,1,'2026-01-07 16:26:36');
INSERT INTO `progreso_modulo` VALUES (2,1,20,90,1,'2026-01-07 16:26:37');
INSERT INTO `progreso_modulo` VALUES (3,1,23,96,1,'2026-01-07 16:30:57');
INSERT INTO `progreso_modulo` VALUES (4,1,18,79,1,'2026-01-07 16:55:16');
INSERT INTO `progreso_modulo` VALUES (5,1,18,80,1,'2026-01-07 16:55:17');
INSERT INTO `progreso_modulo` VALUES (6,1,18,89,1,'2026-01-07 16:55:18');
INSERT INTO `progreso_modulo` VALUES (7,1,19,82,1,'2026-01-07 16:55:37');
INSERT INTO `progreso_modulo` VALUES (8,1,19,83,1,'2026-01-07 16:55:38');
INSERT INTO `progreso_modulo` VALUES (9,1,21,86,1,'2026-01-07 16:55:56');
INSERT INTO `progreso_modulo` VALUES (10,1,21,88,1,'2026-01-07 16:55:57');
INSERT INTO `progreso_modulo` VALUES (11,2,19,82,1,'2026-01-08 08:45:03');
INSERT INTO `progreso_modulo` VALUES (12,2,19,83,1,'2026-01-08 08:45:05');
INSERT INTO `progreso_modulo` VALUES (13,1,24,97,1,'2026-01-08 09:18:43');
INSERT INTO `progreso_modulo` VALUES (14,1,27,99,1,'2026-01-13 11:45:25');
/*!40000 ALTER TABLE `progreso_modulo` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `progreso_modulos`
--

DROP TABLE IF EXISTS `progreso_modulos`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `progreso_modulos` (
  `id` int NOT NULL AUTO_INCREMENT,
  `usuario_id` int NOT NULL,
  `modulo_id` int NOT NULL,
  `completado` tinyint(1) DEFAULT NULL,
  `fecha_inicio` datetime DEFAULT NULL,
  `fecha_completado` datetime DEFAULT NULL,
  `tiempo_dedicado_minutos` int DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `usuario_id` (`usuario_id`),
  KEY `modulo_id` (`modulo_id`),
  CONSTRAINT `progreso_modulos_ibfk_1` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`id`),
  CONSTRAINT `progreso_modulos_ibfk_2` FOREIGN KEY (`modulo_id`) REFERENCES `modulos` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `progreso_modulos`
--

LOCK TABLES `progreso_modulos` WRITE;
/*!40000 ALTER TABLE `progreso_modulos` DISABLE KEYS */;
/*!40000 ALTER TABLE `progreso_modulos` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `quizzes`
--

DROP TABLE IF EXISTS `quizzes`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `quizzes` (
  `id` int NOT NULL AUTO_INCREMENT,
  `modulo_id` int DEFAULT NULL,
  `curso_id` int NOT NULL,
  `titulo` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL,
  `descripcion` text COLLATE utf8mb4_unicode_ci,
  `instrucciones` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `tiempo_limite` int DEFAULT NULL COMMENT 'En minutos, NULL = sin límite',
  `intentos_permitidos` int DEFAULT '1',
  `fecha_apertura` datetime DEFAULT NULL,
  `fecha_cierre` datetime DEFAULT NULL,
  `calificacion_minima` float DEFAULT '60',
  `mostrar_respuestas` tinyint(1) DEFAULT '0',
  `mostrar_calificacion` tinyint(1) DEFAULT '1',
  `activo` tinyint(1) DEFAULT '1',
  `fecha_creacion` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_quizzes_curso_id` (`curso_id`),
  KEY `idx_quizzes_activo` (`activo`),
  KEY `idx_quizzes_fecha_apertura` (`fecha_apertura`),
  KEY `idx_quizzes_fecha_cierre` (`fecha_cierre`),
  KEY `modulo_id` (`modulo_id`),
  CONSTRAINT `quizzes_ibfk_1` FOREIGN KEY (`curso_id`) REFERENCES `curso` (`id`) ON DELETE CASCADE,
  CONSTRAINT `quizzes_ibfk_2` FOREIGN KEY (`modulo_id`) REFERENCES `modulos` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=8 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `quizzes`
--

LOCK TABLES `quizzes` WRITE;
/*!40000 ALTER TABLE `quizzes` DISABLE KEYS */;
INSERT INTO `quizzes` VALUES (4,NULL,18,'examen','EXAMEN DE COOCIMIENTOS PRUEBA BASICA','SOY JULIAN',7,1,NULL,NULL,60,0,1,1,'2025-12-26 17:35:43');
INSERT INTO `quizzes` VALUES (5,NULL,21,'examen','sadasdsadasdsad','asdasdsadasd',7,1,'2026-01-02 15:51:00','2026-01-08 15:51:00',60,0,1,1,'2025-12-29 20:51:37');
INSERT INTO `quizzes` VALUES (6,NULL,19,'examen PROGRAMACION','SADSADSADSADSA','CUESTIONARIO SELECCION MULTIPLE CON UNICA RESPUESTA',20,2,'2025-12-31 15:03:00','2025-12-31 15:03:00',60,1,1,1,'2025-12-30 20:04:02');
INSERT INTO `quizzes` VALUES (7,NULL,23,'examen PROGRAMACION','prueba prueba prueba','pruebaaaaaaa',11,2,'2026-01-07 16:38:00','2026-01-08 16:38:00',60,1,1,1,'2026-01-07 21:38:22');
/*!40000 ALTER TABLE `quizzes` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `recursos`
--

DROP TABLE IF EXISTS `recursos`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `recursos` (
  `id` int NOT NULL AUTO_INCREMENT,
  `modulo_id` int NOT NULL,
  `titulo` varchar(200) NOT NULL,
  `descripcion` text,
  `tipo` varchar(50) DEFAULT NULL,
  `archivo_url` varchar(500) DEFAULT NULL,
  `tamaño_kb` int DEFAULT NULL,
  `orden` int DEFAULT NULL,
  `activo` tinyint(1) DEFAULT NULL,
  `fecha_creacion` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `modulo_id` (`modulo_id`),
  CONSTRAINT `recursos_ibfk_1` FOREIGN KEY (`modulo_id`) REFERENCES `modulos` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `recursos`
--

LOCK TABLES `recursos` WRITE;
/*!40000 ALTER TABLE `recursos` DISABLE KEYS */;
/*!40000 ALTER TABLE `recursos` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `respuestas_intento`
--

DROP TABLE IF EXISTS `respuestas_intento`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `respuestas_intento` (
  `id` int NOT NULL AUTO_INCREMENT,
  `intento_id` int NOT NULL,
  `pregunta_id` int NOT NULL,
  `respuesta_texto` text,
  `puntuacion_obtenida` float DEFAULT NULL,
  `es_correcta` tinyint(1) DEFAULT NULL,
  `tiempo_respuesta` float DEFAULT NULL,
  `fecha_respuesta` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `intento_id` (`intento_id`),
  KEY `pregunta_id` (`pregunta_id`),
  CONSTRAINT `respuestas_intento_ibfk_1` FOREIGN KEY (`intento_id`) REFERENCES `intentos_quiz` (`id`),
  CONSTRAINT `respuestas_intento_ibfk_2` FOREIGN KEY (`pregunta_id`) REFERENCES `preguntas_quiz` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `respuestas_intento`
--

LOCK TABLES `respuestas_intento` WRITE;
/*!40000 ALTER TABLE `respuestas_intento` DISABLE KEYS */;
/*!40000 ALTER TABLE `respuestas_intento` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `tareas`
--

DROP TABLE IF EXISTS `tareas`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `tareas` (
  `id` int NOT NULL AUTO_INCREMENT,
  `modulo_id` int NOT NULL,
  `titulo` varchar(200) NOT NULL,
  `descripcion` text,
  `tipo` varchar(50) DEFAULT NULL,
  `fecha_limite` datetime DEFAULT NULL,
  `puntos_maximos` int DEFAULT NULL,
  `orden` int DEFAULT NULL,
  `activo` tinyint(1) DEFAULT NULL,
  `fecha_creacion` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `modulo_id` (`modulo_id`),
  CONSTRAINT `tareas_ibfk_1` FOREIGN KEY (`modulo_id`) REFERENCES `modulos` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=8 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `tareas`
--

LOCK TABLES `tareas` WRITE;
/*!40000 ALTER TABLE `tareas` DISABLE KEYS */;
INSERT INTO `tareas` VALUES (1,79,'sadsadsad','sadsadsadsas','archivo','2025-12-27 17:51:00',100,1,1,'2025-12-26 17:51:10');
INSERT INTO `tareas` VALUES (2,79,'sadsadsad','ASDASDSADASD','url','2026-01-03 16:17:00',100,1,1,'2025-12-26 21:17:05');
INSERT INTO `tareas` VALUES (3,84,'instalacion de visual studio code','entorno de programac','texto','2025-12-30 12:04:00',100,1,1,'2025-12-27 17:05:04');
INSERT INTO `tareas` VALUES (4,88,'proyecto basico login y register','crear un login y register con laravel desde 0s','url','2026-01-02 20:16:00',100,1,1,'2025-12-29 20:16:55');
INSERT INTO `tareas` VALUES (5,86,'proyecto basico login y register','asdasdsadsadasdsadsadsad','archivo','2026-01-03 16:19:00',100,1,1,'2025-12-29 21:19:20');
INSERT INTO `tareas` VALUES (6,80,'proyecto basico login y register','PROYECTO','texto','2026-01-10 14:59:00',100,1,1,'2025-12-30 19:59:44');
INSERT INTO `tareas` VALUES (7,96,'prueba prueba','prueba prueba','url','2026-01-08 06:46:00',100,1,1,'2026-01-06 20:46:29');
/*!40000 ALTER TABLE `tareas` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `usuario`
--

DROP TABLE IF EXISTS `usuario`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `usuario` (
  `id` int NOT NULL AUTO_INCREMENT,
  `nombre` varchar(100) NOT NULL,
  `email` varchar(120) NOT NULL,
  `password` varchar(200) NOT NULL,
  `rol` varchar(20) DEFAULT NULL,
  `tipo_suscripcion` varchar(50) DEFAULT NULL,
  `fecha_suscripcion` datetime DEFAULT NULL,
  `fecha_expiracion` datetime DEFAULT NULL,
  `fecha_creacion` datetime DEFAULT NULL,
  `activo` tinyint(1) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `ix_usuario_email` (`email`)
) ENGINE=InnoDB AUTO_INCREMENT=23 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `usuario`
--

LOCK TABLES `usuario` WRITE;
/*!40000 ALTER TABLE `usuario` DISABLE KEYS */;
INSERT INTO `usuario` VALUES (1,'Administrador','admin@uniagraria.edu.co','scrypt:32768:8:1$2Nyb4De9y4hCZW6O$ab1c155d81d17c113cd85de2d4c0d65060e17be9a3a66f87804d20338ee0d7c68bb4c50fd2fda3cfb75334e5f5abe4b6f6ea7e320ff7f957b936d796618ca5eb','admin','basico','2026-01-13 18:39:16','2026-02-12 18:39:16','2025-11-17 18:04:40',1);
INSERT INTO `usuario` VALUES (2,'juli','test@uniagraria.edu.co','scrypt:32768:8:1$iZ4LBFYnSPcUMeYQ$32e49f260b3a4c313bff6623a4087dc09a9add910108bd0a1d4b33fc23ea93a57d8e929b3f83a53d39b82f1c1f8ed165c4546c2dd78828e16167f0f6b6d9e6c0','user','idiomas','2025-12-04 19:41:23','2026-12-04 19:41:23','2025-11-18 21:07:35',1);
INSERT INTO `usuario` VALUES (3,'julian','BIBLIO@test.com','scrypt:32768:8:1$gN6ubz8DgZ4irSmD$c4f2a9565c9e0bd38f154e02d055682fff01251ae63b4750c9a708c266beb8578e2670adaee91c7ca61514daa3c18812ebc20c3a584069c10701fe07f353e474','user',NULL,NULL,NULL,'2025-11-26 12:57:52',1);
INSERT INTO `usuario` VALUES (4,'maria cruz','maricruz@uniagraria.edu.co','scrypt:32768:8:1$OLjirKu0xbP9dX8T$bbbe9d868c5e9c2745159e5d09c7de8e20c0cd1db848000002e59077313f43b5f109e17a4b4b6d2ea9cbfe7df9f1a22951e2a8b1b5bbafd31d4d23bfe059792d','user',NULL,NULL,NULL,'2025-11-29 00:16:08',1);
INSERT INTO `usuario` VALUES (5,'Hanna Cantor','hanna@uniagraria.edu.co','scrypt:32768:8:1$rmxG0yJjfOGBNED2$b3e2473b408f0e87cd06b6250de0e950a1bc76fc2d708cc5bd0423e7f3d20e21223537a37969a79e3bf4dd60300113a3b1327480827b53aef8007808f7c71cad','user','basico','2025-12-04 20:57:35','2026-12-04 20:57:35','2025-12-04 20:54:35',1);
INSERT INTO `usuario` VALUES (6,'Alumno 1','alumno1@uniagraria.edu.co','hashed_password1','user',NULL,NULL,NULL,NULL,1);
INSERT INTO `usuario` VALUES (7,'Alumno 2','alumno2@uniagraria.edu.co','hashed_password2','user',NULL,NULL,NULL,NULL,1);
INSERT INTO `usuario` VALUES (8,'Alumno 3','alumno3@uniagraria.edu.co','hashed_password3','user',NULL,NULL,NULL,NULL,1);
INSERT INTO `usuario` VALUES (17,'Leidy Farías','farias.leidy@uniagraria.edu.co','scrypt:32768:8:1$AIwB5JeYdWu30Tr4$3e33a1358b93a6ebda6f0224054e8a3163be632e60a6a8199f602eaf15c9eb04d7ae6d226127c07d3a2755dab7a0b66ffdae3208a8a154cbcd2fe5e729dd539a','user','basico','2025-12-06 17:14:14','2026-01-05 17:14:14','2025-12-06 17:10:07',1);
INSERT INTO `usuario` VALUES (18,'pepito perez','pepito@uniagraria.edu.co','scrypt:32768:8:1$EFLHOsITXzOzn5V9$3c9f321a3a180cb7e856a995004da2e2940f561485718eb23269a15c73d4973e5c64786cb3276a5d7c90402866d5c65b9e40517a4bc61b4bad5b8626e21787a7','user','idiomas','2025-12-09 20:36:36','2026-12-09 20:36:36','2025-12-09 20:35:16',0);
INSERT INTO `usuario` VALUES (19,'prueba123','prueba123@uniagraria.edu.co','scrypt:32768:8:1$4hsXOrLGgB12pTas$1e7f48aa58b6de899e865a75c334e24a60c3f426c1c95f747c1b1980f14284a94d112f03bc12eddf70c8bed5de2583cdf45806cc4bf4c140618645b130653392','user','idiomas','2025-12-10 14:07:11','2026-12-10 14:07:11','2025-12-10 14:05:18',1);
INSERT INTO `usuario` VALUES (20,'andres profe ','andresprofe@uniagraria.edu.co','scrypt:32768:8:1$MCr236usSTL7WNuU$4ba3bff3eb825c141088111cb657e9fb2e7566967faf21fb149300f5c83c8fe0d1842e69157e47e0000cb0c51924f2368469eec4f325c582a48f513ad2b5133e','user','homologable','2025-12-12 15:43:07','2026-12-12 15:43:07','2025-12-12 15:41:24',1);
INSERT INTO `usuario` VALUES (21,'prueba33','prueba33@uniagraria.edu.co','scrypt:32768:8:1$MITZBNQAUyjiN7ez$19f7e956d891dff907dfeefe910fd37eddbba12108ed2f5660314a74b79a3f87ff3e38dfbc33b3d8643a3e8023323cb84cd63872c02ef3b7d7eae499f90791d4','user','idiomas','2025-12-13 15:15:15','2026-06-11 15:15:15','2025-12-13 15:12:30',1);
INSERT INTO `usuario` VALUES (22,'juan camiloSSS','tesst@uniagraria.edu.co','scrypt:32768:8:1$vcts5JrpfCAsGF3U$251f930f662bc4adcc943cee25aeb1fcc0b6e5d759212e8662110f99db3f50b3dd2160acb47e749891614481fa26beb95cf3951f2e058a9f2d1417e62c61c6ef','user',NULL,NULL,NULL,'2025-12-30 17:04:49',1);
/*!40000 ALTER TABLE `usuario` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `usuario_componentes`
--

DROP TABLE IF EXISTS `usuario_componentes`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `usuario_componentes` (
  `id` int NOT NULL AUTO_INCREMENT,
  `usuario_id` int NOT NULL,
  `componente_id` int NOT NULL,
  `fecha_desbloqueo` datetime DEFAULT CURRENT_TIMESTAMP,
  `metodo_desbloqueo` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT 'compra, regalo, logro, suscripcion',
  `puntos_usados` int DEFAULT '0',
  `fecha_creacion` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_usuario_componente` (`usuario_id`,`componente_id`),
  KEY `idx_usuario_id` (`usuario_id`),
  KEY `idx_componente_id` (`componente_id`),
  KEY `idx_fecha_desbloqueo` (`fecha_desbloqueo`),
  CONSTRAINT `usuario_componentes_ibfk_1` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`id`) ON DELETE CASCADE,
  CONSTRAINT `usuario_componentes_ibfk_2` FOREIGN KEY (`componente_id`) REFERENCES `componentes_avatar` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Componentes de avatar desbloqueados por cada usuario';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `usuario_componentes`
--

LOCK TABLES `usuario_componentes` WRITE;
/*!40000 ALTER TABLE `usuario_componentes` DISABLE KEYS */;
/*!40000 ALTER TABLE `usuario_componentes` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `voip_calls`
--

DROP TABLE IF EXISTS `voip_calls`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `voip_calls` (
  `id` int NOT NULL AUTO_INCREMENT,
  `call_sid` varchar(100) DEFAULT NULL,
  `from_number` varchar(20) DEFAULT NULL,
  `to_number` varchar(20) DEFAULT NULL,
  `direction` varchar(20) DEFAULT NULL,
  `status` varchar(20) DEFAULT NULL,
  `start_time` datetime DEFAULT NULL,
  `answer_time` datetime DEFAULT NULL,
  `end_time` datetime DEFAULT NULL,
  `duration` int DEFAULT NULL,
  `user_id` int DEFAULT NULL,
  `client_name` varchar(200) DEFAULT NULL,
  `notes` text,
  `created_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `call_sid` (`call_sid`),
  KEY `user_id` (`user_id`),
  CONSTRAINT `voip_calls_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `usuario` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=134 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `voip_calls`
--

LOCK TABLES `voip_calls` WRITE;
/*!40000 ALTER TABLE `voip_calls` DISABLE KEYS */;
INSERT INTO `voip_calls` VALUES (1,'call_2_1764289057','user_2','1','outbound','completed','2025-11-27 19:17:38',NULL,NULL,3,2,'Usuario 1','Llamada desde softphone. Duración: 3s','2025-11-27 19:17:38');
INSERT INTO `voip_calls` VALUES (2,'call_2_1764289058','user_2','1','outbound','completed','2025-11-27 19:17:38',NULL,NULL,3,2,'Usuario 1','Llamada desde softphone. Duración: 3s','2025-11-27 19:17:38');
INSERT INTO `voip_calls` VALUES (12,'call_2_1764289964','user_2','1','outbound','completed','2025-11-27 19:32:45',NULL,NULL,103,2,'Usuario 1','Llamada desde softphone. Duración: 103s','2025-11-27 19:32:45');
INSERT INTO `voip_calls` VALUES (13,'call_2_1764289967','user_2','1','outbound','completed','2025-11-27 19:32:48',NULL,NULL,103,2,'Usuario 1','Llamada desde softphone. Duración: 103s','2025-11-27 19:32:48');
INSERT INTO `voip_calls` VALUES (19,'call_2_1764289968','user_2','1','outbound','completed','2025-11-27 19:32:48',NULL,NULL,103,2,'Usuario 1','Llamada desde softphone. Duración: 103s','2025-11-27 19:32:48');
INSERT INTO `voip_calls` VALUES (25,'call_2_1764289969','user_2','1','outbound','completed','2025-11-27 19:32:50',NULL,NULL,103,2,'Usuario 1','Llamada desde softphone. Duración: 103s','2025-11-27 19:32:50');
INSERT INTO `voip_calls` VALUES (26,'call_2_1764289970','user_2','1','outbound','completed','2025-11-27 19:32:50',NULL,NULL,103,2,'Usuario 1','Llamada desde softphone. Duración: 103s','2025-11-27 19:32:50');
INSERT INTO `voip_calls` VALUES (32,'call_2_1764289971','user_2','1','outbound','completed','2025-11-27 19:32:52',NULL,NULL,103,2,'Usuario 1','Llamada desde softphone. Duración: 103s','2025-11-27 19:32:52');
INSERT INTO `voip_calls` VALUES (38,'call_2_1764289972','user_2','1','outbound','completed','2025-11-27 19:32:52',NULL,NULL,103,2,'Usuario 1','Llamada desde softphone. Duración: 103s','2025-11-27 19:32:52');
INSERT INTO `voip_calls` VALUES (44,'call_2_1764289973','user_2','1','outbound','completed','2025-11-27 19:32:54',NULL,NULL,103,2,'Usuario 1','Llamada desde softphone. Duración: 103s','2025-11-27 19:32:54');
INSERT INTO `voip_calls` VALUES (45,'call_2_1764289974','user_2','1','outbound','completed','2025-11-27 19:32:54',NULL,NULL,103,2,'Usuario 1','Llamada desde softphone. Duración: 103s','2025-11-27 19:32:54');
INSERT INTO `voip_calls` VALUES (51,'call_2_1764289975','user_2','1','outbound','completed','2025-11-27 19:32:56',NULL,NULL,103,2,'Usuario 1','Llamada desde softphone. Duración: 103s','2025-11-27 19:32:56');
INSERT INTO `voip_calls` VALUES (53,'call_2_1764289976','user_2','1','outbound','completed','2025-11-27 19:32:56',NULL,NULL,104,2,'Usuario 1','Llamada desde softphone. Duración: 104s','2025-11-27 19:32:56');
INSERT INTO `voip_calls` VALUES (58,'call_2_1764289977','user_2','1','outbound','completed','2025-11-27 19:32:57',NULL,NULL,104,2,'Usuario 1','Llamada desde softphone. Duración: 104s','2025-11-27 19:32:57');
INSERT INTO `voip_calls` VALUES (59,'call_2_1764289978','user_2','1','outbound','completed','2025-11-27 19:32:59',NULL,NULL,104,2,'Usuario 1','Llamada desde softphone. Duración: 104s','2025-11-27 19:32:59');
INSERT INTO `voip_calls` VALUES (65,'call_2_1764289979','user_2','1','outbound','completed','2025-11-27 19:32:59',NULL,NULL,104,2,'Usuario 1','Llamada desde softphone. Duración: 104s','2025-11-27 19:32:59');
INSERT INTO `voip_calls` VALUES (76,'call_2_1764391870','user_2','1','outbound','completed','2025-11-28 23:51:11',NULL,NULL,41,2,'Usuario 1','Llamada desde softphone. Duración: 41s','2025-11-28 23:51:11');
INSERT INTO `voip_calls` VALUES (78,'call_2_1764392064','user_2','1','outbound','completed','2025-11-28 23:54:25',NULL,NULL,7,2,'Usuario 1','Llamada desde softphone. Duración: 7s','2025-11-28 23:54:25');
INSERT INTO `voip_calls` VALUES (81,'call_2_1764392550','user_2','1','outbound','completed','2025-11-29 00:02:30',NULL,NULL,28,2,'Usuario 1','Llamada desde softphone. Duración: 28s','2025-11-29 00:02:30');
INSERT INTO `voip_calls` VALUES (83,'call_2_1764392854','user_2','1','outbound','completed','2025-11-29 00:07:34',NULL,NULL,16,2,'Usuario 1','Llamada desde softphone. Duración: 16s','2025-11-29 00:07:34');
INSERT INTO `voip_calls` VALUES (85,'call_2_1764393130','user_2','1','outbound','completed','2025-11-29 00:12:11',NULL,NULL,10,2,'Usuario 1','Llamada desde softphone. Duración: 10s','2025-11-29 00:12:11');
INSERT INTO `voip_calls` VALUES (87,'call_2_1764393253','user_2','1','outbound','completed','2025-11-29 00:14:14',NULL,NULL,19,2,'Usuario 1','Llamada desde softphone. Duración: 19s','2025-11-29 00:14:14');
INSERT INTO `voip_calls` VALUES (89,'call_4_1764393420','user_4','1','outbound','completed','2025-11-29 00:17:01',NULL,NULL,25,4,'Usuario 1','Llamada desde softphone. Duración: 25s','2025-11-29 00:17:01');
INSERT INTO `voip_calls` VALUES (91,'call_2_1764402708','user_2','1','outbound','completed','2025-11-29 02:51:48',NULL,NULL,16,2,'Usuario 1','Llamada desde softphone. Duración: 16s','2025-11-29 02:51:48');
INSERT INTO `voip_calls` VALUES (93,'call_2_1764437048','user_2','1','outbound','completed','2025-11-29 12:24:08',NULL,NULL,25,2,'Usuario 1','Llamada desde softphone. Duración: 25s','2025-11-29 12:24:08');
INSERT INTO `voip_calls` VALUES (96,'call_2_1764439395','user_2','1','outbound','completed','2025-11-29 13:03:15',NULL,NULL,23,2,'Usuario 1','Llamada desde softphone. Duración: 23s','2025-11-29 13:03:15');
INSERT INTO `voip_calls` VALUES (98,'call_2_1764440844','user_2','1','outbound','completed','2025-11-29 13:27:25',NULL,NULL,18,2,'Usuario 1','Llamada desde softphone. Duración: 18s','2025-11-29 13:27:25');
INSERT INTO `voip_calls` VALUES (101,'call_2_1764482326','user_2','1','outbound','completed','2025-11-30 00:58:47',NULL,NULL,3,2,'Usuario 1','Llamada desde softphone. Duración: 3s','2025-11-30 00:58:47');
INSERT INTO `voip_calls` VALUES (104,'call_2_1764733936','user_2','1','outbound','completed','2025-12-02 22:52:16',NULL,NULL,19,2,'Usuario 1','Llamada desde softphone. Duración: 19s','2025-12-02 22:52:16');
INSERT INTO `voip_calls` VALUES (105,'call_5_1765059476','user_5','1','outbound','completed','2025-12-06 17:17:57',NULL,NULL,10,5,'Usuario 1','Llamada desde softphone. Duración: 10s','2025-12-06 17:17:57');
INSERT INTO `voip_calls` VALUES (108,'call_2_1765059621','user_2','1','outbound','completed','2025-12-06 17:20:22',NULL,NULL,36,2,'Usuario 1','Llamada desde softphone. Duración: 36s','2025-12-06 17:20:22');
INSERT INTO `voip_calls` VALUES (110,'call_5_1765330284','user_5','1','outbound','completed','2025-12-09 20:31:24',NULL,NULL,3,5,'Usuario 1','Llamada desde softphone. Duración: 3s','2025-12-09 20:31:24');
INSERT INTO `voip_calls` VALUES (111,'call_2_1765330369','user_2','5','outbound','completed','2025-12-09 20:32:49',NULL,NULL,7,2,'Usuario 5','Llamada desde softphone. Duración: 7s','2025-12-09 20:32:49');
INSERT INTO `voip_calls` VALUES (112,'call_2_1765330399','user_2','5','outbound','completed','2025-12-09 20:33:20',NULL,NULL,19,2,'Usuario 5','Llamada desde softphone. Duración: 19s','2025-12-09 20:33:20');
INSERT INTO `voip_calls` VALUES (113,'call_19_1765511323','user_19','1','outbound','completed','2025-12-11 22:48:44',NULL,NULL,12,19,'Usuario 1','Llamada desde softphone. Duración: 12s','2025-12-11 22:48:44');
INSERT INTO `voip_calls` VALUES (114,'call_2_1765511401','user_2','1','outbound','completed','2025-12-11 22:50:01',NULL,NULL,30,2,'Usuario 1','Llamada desde softphone. Duración: 30s','2025-12-11 22:50:01');
INSERT INTO `voip_calls` VALUES (117,'call_21_1765675455','user_21','1','outbound','completed','2025-12-13 20:24:15',NULL,NULL,6,21,'Usuario 1','Llamada desde softphone. Duración: 6s','2025-12-13 20:24:15');
INSERT INTO `voip_calls` VALUES (119,'call_21_1766085172','user_21','1','outbound','completed','2025-12-18 14:12:52',NULL,NULL,17,21,'Usuario 1','Llamada desde softphone. Duración: 17s','2025-12-18 14:12:52');
INSERT INTO `voip_calls` VALUES (120,'call_21_1766085195','user_21','1','outbound','completed','2025-12-18 14:13:15',NULL,NULL,16,21,'Usuario 1','Llamada desde softphone. Duración: 16s','2025-12-18 14:13:15');
INSERT INTO `voip_calls` VALUES (121,'call_2_1766435463','user_2','1','outbound','completed','2025-12-22 15:31:04',NULL,NULL,13,2,'Usuario 1','Llamada desde softphone. Duración: 13s','2025-12-22 15:31:04');
INSERT INTO `voip_calls` VALUES (124,'call_2_1766435490','user_2','1','outbound','completed','2025-12-22 15:31:31',NULL,NULL,11,2,'Usuario 1','Llamada desde softphone. Duración: 11s','2025-12-22 15:31:31');
INSERT INTO `voip_calls` VALUES (125,'call_1_1767155319','user_1','2','outbound','completed','2025-12-30 23:28:39',NULL,NULL,18,1,'Usuario 2','Llamada desde softphone. Duración: 18s','2025-12-30 23:28:39');
INSERT INTO `voip_calls` VALUES (126,'call_2_1767155327','user_2','1','outbound','completed','2025-12-30 23:28:48',NULL,NULL,31,2,'Usuario 1','Llamada desde softphone. Duración: 31s','2025-12-30 23:28:48');
INSERT INTO `voip_calls` VALUES (127,'call_2_1767897972','user_2','1','outbound','completed','2026-01-08 13:46:13',NULL,NULL,6,2,'Usuario 1','Llamada desde softphone. Duración: 6s','2026-01-08 13:46:13');
INSERT INTO `voip_calls` VALUES (128,'call_1_1767897980','user_1','2','outbound','completed','2026-01-08 13:46:21',NULL,NULL,10,1,'Usuario 2','Llamada desde softphone. Duración: 10s','2026-01-08 13:46:21');
INSERT INTO `voip_calls` VALUES (129,'call_2_1768001154','user_2','1','outbound','completed','2026-01-09 18:25:55',NULL,NULL,4,2,'Usuario 1','Llamada desde softphone. Duraci�n: 4s','2026-01-09 18:25:55');
INSERT INTO `voip_calls` VALUES (130,'call_1_1768001162','user_1','2','outbound','completed','2026-01-09 18:26:03',NULL,NULL,10,1,'Usuario 2','Llamada desde softphone. Duraci�n: 10s','2026-01-09 18:26:03');
INSERT INTO `voip_calls` VALUES (131,'call_2_1768333459','user_2','1','outbound','completed','2026-01-13 14:44:20',NULL,NULL,34,2,'Usuario 1','Llamada desde softphone. Duración: 34s','2026-01-13 14:44:20');
INSERT INTO `voip_calls` VALUES (132,'call_1_1768333468','user_1','2','outbound','completed','2026-01-13 14:44:28',NULL,NULL,40,1,'Usuario 2','Llamada desde softphone. Duración: 40s','2026-01-13 14:44:28');
INSERT INTO `voip_calls` VALUES (133,'call_1_1768371648','user_1','1','outbound','completed','2026-01-14 01:20:49',NULL,NULL,3,1,'Usuario 1','Llamada desde softphone. Duración: 3s','2026-01-14 01:20:49');
/*!40000 ALTER TABLE `voip_calls` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `voip_configurations`
--

DROP TABLE IF EXISTS `voip_configurations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `voip_configurations` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int DEFAULT NULL,
  `record_calls` tinyint(1) DEFAULT NULL,
  `created_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `user_id` (`user_id`),
  CONSTRAINT `voip_configurations_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `usuario` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `voip_configurations`
--

LOCK TABLES `voip_configurations` WRITE;
/*!40000 ALTER TABLE `voip_configurations` DISABLE KEYS */;
/*!40000 ALTER TABLE `voip_configurations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `voip_devices`
--

DROP TABLE IF EXISTS `voip_devices`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `voip_devices` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int DEFAULT NULL,
  `device_name` varchar(100) DEFAULT NULL,
  `device_token` varchar(200) DEFAULT NULL,
  `is_online` tinyint(1) DEFAULT NULL,
  `last_seen` datetime DEFAULT NULL,
  `created_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `device_token` (`device_token`),
  KEY `user_id` (`user_id`),
  CONSTRAINT `voip_devices_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `usuario` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `voip_devices`
--

LOCK TABLES `voip_devices` WRITE;
/*!40000 ALTER TABLE `voip_devices` DISABLE KEYS */;
/*!40000 ALTER TABLE `voip_devices` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `whatsapp_mensajes`
--

DROP TABLE IF EXISTS `whatsapp_mensajes`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `whatsapp_mensajes` (
  `id` int NOT NULL AUTO_INCREMENT,
  `message_sid` varchar(100) DEFAULT NULL,
  `from_number` varchar(20) DEFAULT NULL,
  `to_number` varchar(20) DEFAULT NULL,
  `body` text,
  `media_url` varchar(500) DEFAULT NULL,
  `media_type` varchar(50) DEFAULT NULL,
  `status` varchar(20) DEFAULT NULL,
  `direction` varchar(10) DEFAULT NULL,
  `lead_id` int DEFAULT NULL,
  `usuario_id` int DEFAULT NULL,
  `conversacion_id` int DEFAULT NULL,
  `fecha_envio` datetime DEFAULT NULL,
  `fecha_entrega` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `message_sid` (`message_sid`),
  KEY `lead_id` (`lead_id`),
  KEY `usuario_id` (`usuario_id`),
  KEY `conversacion_id` (`conversacion_id`),
  KEY `ix_whatsapp_mensajes_from_number` (`from_number`),
  CONSTRAINT `whatsapp_mensajes_ibfk_1` FOREIGN KEY (`lead_id`) REFERENCES `leads` (`id`),
  CONSTRAINT `whatsapp_mensajes_ibfk_2` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`id`),
  CONSTRAINT `whatsapp_mensajes_ibfk_3` FOREIGN KEY (`conversacion_id`) REFERENCES `conversaciones_bot` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `whatsapp_mensajes`
--

LOCK TABLES `whatsapp_mensajes` WRITE;
/*!40000 ALTER TABLE `whatsapp_mensajes` DISABLE KEYS */;
/*!40000 ALTER TABLE `whatsapp_mensajes` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Dumping routines for database 'microcursos_uniagraria'
--
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-01-15 11:32:11
