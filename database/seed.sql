-- =====================================================================
-- Art.monia 3 capas - POBLADO INICIAL de la tabla productos.
-- Datos de ejemplo para ver el catálogo lleno al probar el sistema.
-- Ejecutar DESPUÉS de schema.sql.
-- =====================================================================

INSERT INTO productos (nombre, categoria, precio, stock) VALUES
    ('Almohada Memory Foam',   'Almohadas', 89900,  25),
    ('Almohada de Espuma',     'Almohadas', 45000,  40),
    ('Almohada Siliconada',    'Almohadas', 52000,  30),
    ('Cojín Decorativo Beige', 'Cojines',   38000,  60),
    ('Cojín Lumbar Verde',     'Cojines',   42000,  35),
    ('Juego de Sábanas Queen', 'Lencería',  120000, 20),
    ('Cubrelecho Doble',       'Lencería',  95000,  15),
    ('Protector de Colchón',   'Lencería',  60000,  50);
