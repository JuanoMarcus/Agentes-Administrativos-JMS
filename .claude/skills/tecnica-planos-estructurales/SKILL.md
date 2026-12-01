---
name: tecnica-planos-estructurales
description: >
  Agente de Planos Estructurales de JMS (área Técnica). This skill should be used when the user asks to
  "completar el plano", "dibujar los detalles", "detalle de uniones", "detalle de anclaje", "placa base",
  "agregar un corte", "elevación del eje", "rehacer la lámina", "plano estructural en DXF", "revisar el plano",
  or shares a DXF/DWG or PDF de planos estructurales (techumbres metálicas, marcos, estructuras sobre
  albañilería u hormigón existente) para desarrollarlo con el estándar gráfico JMS.
metadata:
  version: "0.1.0"
---


# Planos estructurales JMS

Usa esta skill para dibujar o completar planos estructurales de JMS en DXF: plantas, marcos, elevaciones de ejes, detalles de uniones, anclajes a estructura existente y cuadros de especificaciones. El estándar viene del plano JMS C-CAA-1927-001 rev A (Casa Avenida Alemania, techumbre metálica) y de sus imágenes en `references/`.

## Flujo de trabajo

1. **Leer el plano base** con `ezdxf`:
   - Unidades (`$INSUNITS`, normalmente mm).
   - Inserción del bloque `FORMATO JMS` (lámina A1 a escala 50) y del sello `timbre-jms`.
   - Capas, estilos de texto y estilos de cota.
   - Textos dentro de la lámina, para entender ejes, perfiles y llamadas existentes.
2. **Renderizar para ver** con `scripts/render_preview.py <dxf> <png> x0 y0 x1 y1` (variables de entorno `FW` y `DPI` para tamaño y resolución). Revisa la lámina completa y luego haz zoom a marcos y detalles. Si hay un PDF de referencia, rasterízalo con `pdftoppm` y compara.
3. **Definir el alcance y los supuestos.** Lista qué falta: detalles llamados pero no dibujados, cortes necesarios, uniones a estructura existente. Pregunta al usuario lo que no se pueda inferir y cambie el diseño, por ejemplo la sección de la cadena existente o el sistema de apoyo. Lo demás se supone y se marca "VERIFICAR".
4. **Dibujar** con `scripts/jmsdraw.py` (clases `Sheet` y `F`). Usa `scripts/ejemplo_detalles_uniones.py` como plantilla:
   - Copia el formato y el sello de la lámina 001 desplazados, por ejemplo con `DY=-31000`.
   - Actualiza los atributos del rótulo.
   - Dibuja cada detalle en coordenadas locales en mm reales con `F(origen, factor)`.
5. **Revisar el render** de cada lámina. Corrige superposiciones de textos, notas dentro de achurados, cotas que cruzan dibujos y achurados demasiado densos. Ejecuta `doc.audit()` y verifica que entregue 0 errores.
6. **Entregar** el DXF, un PDF de vista previa (render de las láminas) y la lista de supuestos y de puntos por verificar en terreno.

## Estándar gráfico JMS

**Lámina y rótulo:**
- Modelo en mm a escala real. Lámina = bloque `FORMATO JMS` insertado a escala 50 (A1, ploteo 1:50).
- Atributos del rótulo:
  - `PROYECTO`, `TITULO1`, `TITULO2`.
  - `#-###-###-###` = N° de plano, formato `C-<CÓD>-<N° proyecto>-<NNN>`.
  - `NOMBRE` = archivo `.dwg`, `ESCALA` (`1:50` o `INDICADA`).
  - `INGENIERO`, `DIBUJANTE`, `REVISO`, `FECHA`.
  - Fila de revisión: tag `0` = letra, `##-##-##` = fecha dd/mm/aa, `#.#.#.` = iniciales, descripción `EMITIDO PARA REVISION`.
  - Modifica solo los atributos que ya tienen texto.
- Sello `timbre-jms`: tag `04-08-08` = fecha (`27-NOVIEMBRE-2026`), tag `CONSTRUCCION` = `REVISION` o `CONSTRUCCION`.

**Capas:**

| Capa | Uso |
|---|---|
| `forma` | Geometría |
| `seg` | Ocultas |
| `ejes` | Ejes (línea CENTRO) |
| `tx` | Textos y llamadas (romans) |
| `tx2` | Títulos (ROMAND) |
| `cotas` | Cotas |
| `ach` | Achurados |

**Textos:**
- Normales: estilo `romans`, altura 100 en modelo (2 mm en papel).
- Títulos de vistas: estilo `ROMAND`, altura 200 a 250, subrayados (`%%U` o polilínea gruesa).
- Bajo cada título: `(DIMENSIONES EN mm.)` y `Esc. 1:xx`.

**Escalas y unidades:**
- Plantas, marcos, frontones y elevaciones de ejes: 1:50, cotas en cm (dimstyle `1 ES A 50`, dimlfac 0,1).
- Detalles: 1:20 o 1:10, cotas en mm (dibujados ×2,5 o ×5).
- Secciones de detalle: 1:10 o 1:5, en mm (×5 o ×10).
- Perfiles tipo: 1:10.
- Dimstyles: `1 ES A 10` (×5 → mm). La librería crea `JMS 1-20 mm`, `JMS 1-10 mm` y `JMS 1-5 mm`.

**Nomenclatura:**
- Perfiles tubulares: símbolo de cuadrado con diagonal + `150x50x4` (función `TUBE_LABEL`). En títulos de perfiles: `□ 150/50/4`.
- Costaneras: `C 150x50x3`.
- Vigas: `VIGA □ 150x50x3`.
- Marcos: `MARCO TIPO n`, `FRONTON`.

**Llamadas de detalle:**
- Círculo sobre el elemento, línea guía y bloque `DETALLE` (escala 50).
- Atributo `1` = N° de detalle. Atributo `-` = lámina donde está el detalle; se deja `-` si está en la misma lámina.

**Marcas de corte:** trazo grueso con flecha sólida y letra (A-A, B-B, …), en ambos extremos del corte (`SECT`).

**Soldadura:**
- Símbolo con flecha, círculo de todo contorno, filete bajo la línea de referencia y cola `TIP` (`WELD`).
- Regla: en conexiones no especificadas, filete de 5 mm en todo el contorno.

**Elementos existentes:**
- Contorno segmentado (HIDDEN) con achurado `AR-CONC`.
- Línea de corte en zigzag donde se interrumpen.
- Rótulos `CADENA HORMIGON EXISTENTE` y `ESTRUCTURA EXISTENTE`. Albañilería con patrón de ladrillo.

**Llamadas de texto:** flecha al elemento. La primera línea va sobre una línea de referencia horizontal y el resto debajo, sin línea (`NOTE`).

## Soluciones típicas JMS (techumbres metálicas sobre albañilería reforzada)

**Apoyo de pilar en cadena de hormigón existente:** Detalle (vista transversal al muro) + Sección A-A (vista en el plano del muro) + Sección B-B (planta de la placa).
- Pilar □150x50x4 con PL BASE 250x150x10. Pilar □100x50x4 con PL BASE 250x100x10.
- 2 PL ATIEZADOR e=10mm de 100 mm de alto, en el plano del muro.
- 2 PERNOS HILTI HAS V36 ø 1/2" L=111mm, separados 150 (50 al borde de la placa), APLICAR HIT-RE 500V3 ADHESIVO EPOXICO.
- GROUTING DE NIVELACION bajo la placa.
- Columna de borde (pilar en el extremo de la cadena): placa excéntrica, atiezador solo hacia el lado interior, pernos a 75 del extremo ("DETALLE ANCLAJE COLUMNA DE BORDE").

**Cumbrera:** vigas □150x50x4 unidas a inglete, con PL e=6mm en ambas caras (150 a cada lado de la cumbrera, retiro de 15 a los bordes del tubo, alto 120) y soldadura TIP. Sección D-D a 1:10. En frontones, pilar □150x50x4 bajo la cumbrera.

**Cruce de diagonales en cruz (□100x50x4):** una diagonal continua y la otra interrumpida, soldada con TIP a ambos lados.

**Elevación de eje:** nombres de marcos arriba, vigas rotuladas, arriostramiento en cruz en un paño, cadena y albañilería existentes abajo, cotas entre ejes en cm y burbujas de ejes.

**Cuadro de ESPECIFICACIONES:**
1. Dimensiones en cm s.i.c.
2. Cotas de nivel en m.
3. Acero estructural e insertos A36 o A270.
4. Soldadura E70XX AWS.
5. Zona sísmica y tipo de suelo según NCh433.
6. Sobrecargas (techo 30 kg/m²).
7. Tensiones de terreno.
8. Conexiones no especificadas: filete de 5 mm en todo el contorno.
9. Nivel de placas base definido en terreno, con grouting de nivelación para que todas queden a una misma cota.

## Organización de láminas

- JMS prefiere una sola lámina A1 con todo: planta, marcos, elevaciones, detalles, perfiles y especificaciones, reorganizando el espacio.
- Si no cabe, agrega una lámina `-002` con el mismo formato y actualiza las llamadas de la 001.
- Ordena los detalles en filas: cada detalle seguido de sus secciones, con el título bajo el dibujo.

## Revisión antes de entregar

- Cada llamada tiene su detalle y cada corte su sección, y los números coinciden.
- Las cotas están en la unidad indicada en el título (cm o mm) y las escalas son coherentes con el factor de dibujo.
- Los perfiles, placas y pernos coinciden entre el detalle, las secciones y el cuadro de especificaciones.
- No hay textos sobre achurados ni superpuestos, y nada se sale del marco ni pisa el rótulo o el sello.
- Los supuestos están marcados "VERIFICAR" en la lámina y listados en la respuesta.
- `doc.audit()` sin errores.

## Límites

Esta skill dibuja y documenta. El dimensionamiento estructural (cálculo de perfiles, anclajes y soldaduras) debe venir de una memoria de cálculo o quedar indicado como supuesto para revisión del ingeniero. El plano lo firma el ingeniero de JMS.

## Material de referencia

- `references/ref_lamina_completa_C-CAA-1927-001.png`: lámina completa de referencia.
- `references/ref_detalle1_secciones.png`, `references/ref_detalle3_4_borde_perfiles.png`: detalles, secciones y perfiles.
- `references/ref_elevacion_eje.png`: elevación de eje con arriostramiento.
- `references/ref_especificaciones.png`: cuadro de especificaciones.
- `scripts/ejemplo_detalles_uniones.py`: lámina C-CAA-1927-002 completa como plantilla (requiere `PLANO_BASE.dxf` con el bloque `FORMATO JMS`).

Dependencias: `pip install ezdxf matplotlib shapely` y `pdftoppm` (poppler) para leer PDF de referencia.
