-- ══════════════════════════════════════════════════════════
-- Biblioteca Virtual — UPeU
-- Simulación local de Amazon RDS / Aurora MySQL
-- Este script se ejecuta automáticamente al iniciar MySQL
-- ══════════════════════════════════════════════════════════

USE biblioteca;

CREATE TABLE IF NOT EXISTS libros (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    titulo      VARCHAR(200) NOT NULL,
    autor       VARCHAR(150) NOT NULL,
    anio        YEAR         NOT NULL,
    isbn        VARCHAR(20)  UNIQUE,
    portada_url VARCHAR(500),
    created_at  TIMESTAMP    DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO libros (titulo, autor, anio, isbn, portada_url) VALUES
(
    'Introduccion a la Computacion en la Nube',
    'Rittinghouse, J.',
    2020,
    '978-0-12-812171-1',
    'libro1.jpg'
),
(
    'AWS in Action',
    'Wittig, A.',
    2023,
    '978-1-617-29953-4',
    'libro2.jpg'
),
(
    'Sistemas Distribuidos',
    'Tanenbaum, A.',
    2017,
    '978-0-13-239227-3',
    'libro3.jpg'
);

-- Verificar inserción
SELECT id, titulo, autor, anio, portada_url FROM libros ORDER BY id;
