-- ============================================================
--  Ejecuta este script en SQL Server Management Studio (SSMS)
--  Servidor: .\SQLEXPRESS   |   Auth: Windows Authentication
-- ============================================================

-- 1. Crear la base de datos (si no existe)
IF NOT EXISTS (
    SELECT name FROM sys.databases WHERE name = N'RegistroUsuarios'
)
BEGIN
    CREATE DATABASE RegistroUsuarios;
    PRINT 'Base de datos RegistroUsuarios creada correctamente.';
END
ELSE
    PRINT 'La base de datos RegistroUsuarios ya existe.';
GO

-- 2. Usar la base de datos
USE RegistroUsuarios;
GO

-- 3. Crear la tabla usuarios (si no existe)
IF NOT EXISTS (
    SELECT * FROM sys.tables WHERE name = N'usuarios'
)
BEGIN
    CREATE TABLE usuarios (
        id                    INT IDENTITY(1,1) PRIMARY KEY,
        nombre                NVARCHAR(100)  NOT NULL,
        apellido              NVARCHAR(100)  NOT NULL,
        email                 NVARCHAR(200)  NOT NULL UNIQUE,
        password_hash         NVARCHAR(255)  NOT NULL,
        telefono              NVARCHAR(30),
        direccion             NVARCHAR(300),
        codigo_postal         NVARCHAR(20),
        fecha_nacimiento      DATE,
        tipo_identificacion   NVARCHAR(10),
        numero_identificacion NVARCHAR(50),
        razon_social          NVARCHAR(200),
        nit_rfc               NVARCHAR(50),
        direccion_fiscal      NVARCHAR(300),
        fecha_registro        DATETIME        NOT NULL DEFAULT GETDATE()
    );
    PRINT 'Tabla usuarios creada correctamente.';
END
ELSE
    PRINT 'La tabla usuarios ya existe.';
GO

-- 4. Verificar
SELECT 'Setup completo. Tabla lista para recibir registros.' AS Estado;
GO
