# LIM La tira de colores · versión 1.0

Laboratorio Interactivo de Matemática pensado para estudiantes de los últimos
años de primaria y los primeros de secundaria. Incluye un espacio de
orientaciones para docentes de matemática.

Su propósito es explorar regularidades numéricas, producir anticipaciones,
controlar búsquedas completas, comparar familias y discutir argumentos.

## Contenidos

- **Explorar la tira:** elegir entre 3 y 6 colores, modificar el orden,
  anticipar el color de un casillero y contrastar la predicción.
- **Intervalos:** encontrar todos los casilleros de un color dentro de un
  intervalo y comprobar la corrección y exhaustividad de la lista.
- **Familias numéricas:** comparar las posiciones generadas por expresiones
  `an + b`, con especial atención a `5n + 4` y `10n + 4`.
- **Desafío 2815:** examinar la suficiencia de cuatro argumentos y ensayar
  contraejemplos.
- **Orientaciones docentes:** sugerencias de uso y referencias matemáticas.

## Ejecutar en una computadora

1. Descomprimir la carpeta.
2. Instalar Python 3.10 o posterior.
3. Abrir una terminal dentro de la carpeta donde está `app.py`.
4. Instalar las dependencias:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Ejecutar la aplicación:

   ```bash
   streamlit run app.py
   ```

6. Abrir la dirección local que muestra Streamlit.

## Publicar con GitHub y Streamlit Community Cloud

1. Crear un repositorio de GitHub y subir el contenido de esta carpeta
   (`app.py`, `lim_math.py`, `requirements.txt`, `tests/` y `.streamlit/`).
2. Crear una aplicación en Streamlit Community Cloud conectada a ese repositorio.
3. Elegir `app.py` como archivo principal y publicar.

No es necesario contratar una base de datos ni configurar credenciales: esta
versión no conserva un registro persistente de las respuestas. El estado de
una sesión puede mantenerse mientras se utiliza la aplicación, pero no se
guarda en una base de datos. Las reflexiones pueden descargarse como archivo
de texto desde la propia interfaz.

## Configuración opcional de contacto

Para mostrar un correo de contacto al pie, establecer la variable de entorno
`LIM_CONTACT_EMAIL` antes de iniciar la aplicación. Si está vacía, no se
muestra ninguna dirección.

## Validaciones matemáticas

Las pruebas automáticas no requieren instalar Streamlit. Desde la carpeta:

```bash
python -m unittest discover -s tests -v
```

Se verifican, entre otros resultados, los rojos 60, 64, 68, 72 y 76 del
intervalo 59–79; el color amarillo del casillero 2815 en una tira de cuatro
colores; y que `10n + 4` describe una subfamilia propia de `5n + 4` para
`n = 0, 1, 2, …`.

## Notas didácticas y fuentes

El LIM ofrece herramientas de exploración y comprobación; verificar muchos
casos no constituye por sí mismo una demostración de una propiedad general.
Por eso las actividades incluyen preguntas sobre procedimientos y
justificaciones.

Materiales de referencia para la adaptación:

- INFoD (2018). *Ateneo 1. Encuentro 1. El caso de la tira de colores*,
  Nivel Secundario, Ciclo Básico.
- Secuencia de enseñanza sobre *La tira de colores* para sexto grado,
  problema del casillero 2815 (2020).

Código desarrollado como recurso para la Diplomatura Universitaria en
Enseñanza de la Matemática. Esta versión es una propuesta inicial sujeta a
revisión matemática, didáctica y de experiencia de uso en el aula.
