# NNN — Tareas

<!-- Plantilla de /spec-tasks. Orden del golden path, agrupado por prioridad:
     todas las P1 primero, y /spec-build se detiene al acabarlas para que el
     usuario las pruebe. Primero el test: cada grupo empieza por los tests de sus
     requisitos (en rojo). Cada tarea: archivos concretos, "Cubre:" con los
     requisitos y "Hecho cuando:" con un comando si es posible. La última tarea
     siempre es `make check`. -->

## P1

- [ ] 1. Tests de R1 (en rojo)
      Archivos: tests/test_<x>.py
      Cubre: R1
      Hecho cuando: los tests fallan por la razón esperada

- [ ] 2. Modelo + migración
      Archivos: app/models/<x>.py, app/models/__init__.py
      Cubre: R1
      Hecho cuando: `make migrations-check` pasa

## Cierre

- [ ] 3. Puerta de calidad
      Hecho cuando: `make check` pasa en verde

## Prueba manual

<!-- La rellena /spec-build al terminar: 3-4 pasos, con su URL, para probarlo a
     mano en el navegador. -->
