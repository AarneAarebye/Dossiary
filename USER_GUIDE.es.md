# Guía del usuario de Dossiary

*¿Nuevo en Dossiary? Estás en el lugar correcto. ¿Buscas los detalles
técnicos — el esquema de la base de datos, los detalles de la migración,
la configuración de pruebas? Consulta [README.md](README.md) (en inglés)
o [README.de.md](README.de.md) (en alemán). Esta guía es deliberadamente
no técnica.*

*[This guide in English](USER_GUIDE.md) · [Diese Anleitung auf Deutsch](USER_GUIDE.de.md) · [Ce guide en français](USER_GUIDE.fr.md) · [简体中文版](USER_GUIDE.zh-Hans.md) · [繁體中文版](USER_GUIDE.zh-Hant.md) · [Այս ուղեցույցը հայերեն](USER_GUIDE.hy.md)*

## ¿Qué es Dossiary?

Dossiary es un archivo de documentos privado y personal. Escaneas o
fotografías tus documentos en papel — facturas, cartas, recibos,
contratos, todo lo que de otro modo acabaría en un cajón — y Dossiary los
mantiene organizados, buscables y legibles, para siempre.

Algunas cosas hacen que Dossiary sea diferente de una "app de gestión
documental" típica:

- **Es solo un archivo.** Un único archivo `dossiary.html`, descargado
  una vez. Sin instalación, sin cuenta, sin suscripción.
- **Si usas una biblioteca local, tus documentos se quedan en tu
  ordenador.** Dossiary funciona en tu navegador y lee y escribe datos
  directamente en una carpeta que eliges en tu propio disco. No se sube
  nada. Si también quieres usar una biblioteca en otros dispositivos,
  puedes configurar Dossiary Sync por separado.
- **Conservas tus datos aunque dejes de usar la app.** Tu biblioteca es
  una carpeta normal con archivos (una pequeña base de datos más tus
  documentos originales) que puedes abrir, copiar o respaldar como
  cualquier otra carpeta.

Si esto te resulta interesante, el resto de esta guía te explica cómo
usar la aplicación en la práctica.

## Primeros pasos

1. **Descarga `dossiary.html`** desde el
   [repositorio de GitHub](https://github.com/AarneAarebye/Dossiary) y
   ábrelo en Chrome o Edge (necesitas uno de estos dos navegadores —
   Safari y Firefox no soportan la tecnología subyacente que la app
   necesita para leer y escribir archivos en tu disco).
2. Verás la pantalla "Ninguna biblioteca abierta". Esto es normal — es lo
   primero que ves antes de elegir una carpeta para tu archivo.

   ![La pantalla inicial "Ninguna biblioteca abierta"](docs/user-guide/es/01-no-library.png)

3. Haz clic en **Abrir o crear una biblioteca…** y elige dónde debe estar tu
   biblioteca — por ejemplo, tu carpeta Documentos. Tu navegador te pedirá
   permiso para leer y escribir en esa carpeta; concédelo, ya que así es
   como Dossiary guarda tus documentos.
4. Como ahí aún no hay ninguna biblioteca, Dossiary te ofrece crear una.
   Escribe un nombre (o deja «Mis documentos») y haz clic en **Crear la
   biblioteca en esta carpeta**. Dossiary crea una carpeta con ese nombre
   terminada en `.dossiary` — `Mis documentos.dossiary` — y dentro un
   pequeño archivo de base de datos y un par de carpetas. Eso es todo lo
   que toca en tu disco. (Si ya creaste tú una carpeta vacía para la
   biblioteca, elígela y haz clic en **Usar esta carpeta como biblioteca**.)
5. A partir de ahí tienes una biblioteca vacía y lista para usar — lista
   para tu primer documento.

La próxima vez que quieras usar Dossiary, simplemente abre de nuevo
`dossiary.html` — la app recuerda esta biblioteca y te ofrece reabrirla
con un solo clic.

## Añadir tu primer documento

Haz clic en **+ Añadir documento**. Esto abre el formulario de captura:

![El formulario vacío "Añadir documento"](docs/user-guide/es/03-capture-blank.png)

1. Haz clic en el recuadro punteado de arriba y elige un archivo — una
   foto o escaneo de tu documento (JPEG/PNG), o un PDF. (Si aún no lo has
   escaneado, el enlace "¿Necesitas escanear primero un documento en
   papel?" te da indicaciones rápidas según tu sistema operativo.)
2. Una vez elegido el archivo, haz clic en **Hacer buscable**. Esto extrae
   el texto de la imagen para que luego sea buscable — por defecto,
   Dossiary reconoce inglés y alemán (español y otros idiomas también
   están disponibles, seleccionándolos en el desplegable). Espera unos
   segundos; el texto extraído aparece en el cuadro de abajo, editable si
   el OCR se equivocó en algo:

   ![OCR terminado, con el texto reconocido ya rellenado](docs/user-guide/es/04-capture-ocr.png)

3. Completa el resto: elige o escribe un **Tipo de documento** (Factura,
   Carta, Recibo — lo que tenga sentido; los tipos nuevos se crean
   simplemente escribiéndolos), un **Título**, la **Fecha** real del
   documento, una **Categoría** y las **Etiquetas** que quieras usar
   luego para filtrar. Nada de esto es obligatorio salvo el tipo de
   documento — rellena solo lo que te resulte útil.

   ![El formulario de captura completado y listo para guardar](docs/user-guide/es/05-capture-filled.png)

4. Haz clic en **Guardar documento**. Ya está — tu documento está ahora
   en tu biblioteca de forma permanente, junto con el texto extraído.

Repite este proceso con tantos documentos como quieras. Dossiary muestra
tus documentos como miniaturas:

![Los documentos como miniaturas tras capturar unos cuantos](docs/user-guide/es/02-table.png)

El interruptor **☰ Lista / ▦ Cuadrícula** junto a "Showing N of M
documents" cambia a una tabla, con una fila por documento, y viceversa; el
control deslizante de al lado ajusta el tamaño de las miniaturas.
**▤ Calendario**, en el mismo interruptor, muestra un mes cada vez con
cada documento en su fecha.

## Volver a encontrarlo

Todo esto tiene sentido para poder encontrar algo de nuevo en segundos,
meses o años después. Encima de tus documentos:

- La **Búsqueda** revisa títulos, categorías, notas, etiquetas y el texto
  reconocido por OCR — así que aunque no recuerdes cómo llamaste a algo,
  escribir una palabra que sabes que aparecía *en* el documento
  normalmente lo encontrará.
- Los **filtros** (categoría, tipo, persona) reducen la lista solo a lo
  que coincide.
- En la tabla, haz clic en cualquier **encabezado de columna** para
  ordenar por ella; las miniaturas siguen el mismo orden.

![Resultados de búsqueda filtrados a un documento coincidente](docs/user-guide/es/06-search.png)

## El montón de papeles del día a día

Capturar un documento a la vez a través del formulario funciona, pero la
mayoría de la gente no recibe su papeleo de uno en uno — llega en pilas,
o sale de un escáner por lotes. Dossiary tiene un camino más ligero para
eso: la **Bandeja de entrada**.

Cada biblioteca tiene una carpeta `inbox` justo al lado de tu archivo de
biblioteca. Coloca ahí los archivos escaneados — arrastrándolos tú mismo,
usando la función "guardar en carpeta" de tu propio escáner, o (para una
versión totalmente automatizada) con el script `scan_watch.py` incluido
y descrito en el README técnico — y luego haz clic en **Revisar bandeja
de entrada** en Dossiary.

Cada archivo que esté esperando ahí se añade de inmediato, con solo un
título derivado del nombre del archivo y nada más rellenado, y aterriza
en una cola de revisión en lugar de tu lista principal de documentos:

![La bandeja de entrada con un escaneo recién añadido, aún sin revisar](docs/user-guide/es/07-inbox.png)

Haz clic en uno para rellenar a tu propio ritmo los detalles que te
importan (categoría, tipo, etiquetas, fecha), y márcalo luego como
**Hecho** — o **archívalo**, o **elimínalo** si resulta que no merece la
pena conservarlo. Nada se descarta nunca en silencio; cualquiera de estas
acciones se puede deshacer desde la propia vista de detalle del
documento.

![La vista de detalle de un documento durante la revisión, con las acciones disponibles](docs/user-guide/es/08-review-detail.png)

Esta es la respuesta práctica a "¿cómo meto todo mi archivo de papel
aquí?": escanea todo hacia la Bandeja de entrada por lotes, y luego ve
trabajando la cola de revisión cuando tengas unos minutos libres, en
lugar de tener que rellenar cuidadosamente un formulario por cada hoja de
papel que escanees.

## Escanear directamente en Dossiary

Si tienes un escáner, Dossiary puede escanear directamente en la Bandeja de
entrada. Para ello necesita una pequeña aplicación auxiliar en tu ordenador:
[dossiary-scan-helper](https://github.com/AarneAarebye/dossiary-scan-helper)
para la mayoría de los escáneres, o [scanix500](https://github.com/AarneAarebye/iX500)
para un ScanSnap iX500.

1. Inicia el asistente.
2. Haz clic en **📷 Escanear**. La primera vez, el cuadro de diálogo pide un
   código de emparejamiento: elige **Pair a Browser…** en el menú del
   asistente e introduce el código de 6 dígitos que muestra.
3. Elige tu escáner y los ajustes, y haz clic en **Escanear**. Las páginas
   llegan a la Bandeja de entrada, listas para revisar.

Dossiary recuerda tu escáner y tus ajustes para la próxima vez. Con un
escáner que puede separar una pila en las hojas en blanco, marca
**Separar la pila en las hojas en blanco** en el diálogo para convertir una
pila en varios documentos: basta con poner una hoja en blanco entre ellos
(Scan Multi).

Para escanear una foto, elija **JPEG** o **PNG** en **Formato** (el
alimentador de documentos solo escanea PDF) y el tamaño de la copia en
**Tamaño del papel**, por ejemplo 10 × 15 cm. Las resoluciones que darían
una imagen enorme no se ofrecen para los tamaños estándar.

## Tu iPhone o iPad

La aplicación Dossiary para iPhone y iPad te muestra tus bibliotecas lejos
del escritorio. Las obtiene de [Dossiary Sync](https://github.com/AarneAarebye/dossiary-sync),
una pequeña aplicación aparte en tu Mac que instalas y con la que compartes
cada biblioteca una vez (consulta sus propias instrucciones).

Dossiary en el navegador solo se conecta con Dossiary Sync, para que una
biblioteca sincronizada siga a salvo mientras la editas aquí:

1. Elige **🛠 Herramientas → 🔗 Dossiary Sync…**.
2. La primera vez, haz clic en **Conectar**: Dossiary Sync muestra un código
   en una notificación en tu Mac. Escríbelo en el diálogo.

Al guardar en el Mac, los cambios se escriben directamente en la biblioteca
del disco. Los cambios hechos en el teléfono se aplican al instante, incluso
con Dossiary abierto en el Mac. Si un guardado en el Mac coincide con un
cambio del teléfono, prevalece el del teléfono y la versión del Mac se
conserva aparte en la carpeta `.kept-aside` de la biblioteca. Si has conectado
Dossiary con Dossiary Sync (arriba), Dossiary Sync lo resuelve y
Dossiary solo muestra un mensaje en la línea de estado: los cambios del Mac de
ese día no se pudieron combinar y están guardados a salvo. Si no lo has
conectado, Dossiary muestra un aviso que indica la carpeta.

Cuando un guardado en el Mac coincide con un cambio de otro dispositivo, un
Dossiary Sync actual combina ambos. Si los dos cambiaron el mismo dato de un
documento, se usa el valor del Mac y un aviso encima de los documentos lo
indica. **Mostrar** enumera lo que se reemplazó: **Restaurar** recupera el otro
valor, **Descartar** solo quita la entrada. Las entradas desaparecen después de
30 días.

## Un breve recorrido por todo lo demás

Una vez que te sientas cómodo con lo básico de arriba, hay más cosas que
merece la pena conocer — cada una es realmente útil, pero ninguna es
necesaria para empezar, así que esta sección es intencionadamente breve.

- **Informes** — totales agrupados por categoría, tipo o persona, con un
  filtro de rango de fechas y un gráfico circular de en qué se fue el
  dinero. Útil para la declaración de la renta o para reembolsos de
  gastos. Haz clic en una fila o un sector para ver los documentos que hay
  detrás.

  ![La vista de Informes, mostrando el número de documentos y los totales por categoría](docs/user-guide/es/09-reports.png)

- **Dividir un recibo** — un recibo puede abarcar varias categorías (un
  tique del supermercado con comida y artículos del hogar). Debajo de los
  campos del formulario de añadir o editar, haz clic en **+ Dividir entre
  categorías** y añade una línea por categoría con su importe y, si
  quieres, una nota. Lo que no dividas se queda en la categoría del
  documento. Los informes por categoría cuentan entonces cada parte donde
  corresponde, y filtrar por una categoría también encuentra documentos
  que pertenecen a ella en parte.

- **Una barra más ordenada** — ¿no usas algunos botones de la barra (por
  ejemplo, sin escáner)? **🛠 Herramientas → 👁 Botones de la barra…** los
  oculta en esta biblioteca; al volver a marcarlos reaparecen.

- **Compartir** — **Compartir…** en el panel de un documento (o en Más ▾
  para varios documentos seleccionados) envía los archivos por Mail,
  Mensajes, AirDrop o cualquier otra aplicación que ofrezca tu sistema.

- **Colecciones** — guarda un grupo de documentos juntos, ya sea a mano
  (seleccionando y añadiendo, o arrastrando documentos sobre el nombre
  de la colección en la barra lateral) o como una "Colección inteligente" que se
  mantiene automáticamente al día con tu búsqueda/filtro actual a medida
  que llegan nuevos documentos. Las carpetas (en Herramientas →
  Gestionar colecciones) mantienen ordenada una lista larga.
- **Archivar** — una marca de "ya no necesito ver esto en mi lista
  diaria, pero no lo borres", independiente de la Papelera.
- **Papelera** — eliminar un documento no destruye nada en el disco; se
  mueve a la Papelera, totalmente recuperable, para siempre (no hay
  botón de "vaciar papelera" — esta app nunca destruye tus datos de
  forma permanente).
- **Revisión de la biblioteca** — **🛠 Herramientas → 🔍 Revisión de la
  biblioteca** muestra, en «Archivos sin documento», los archivos de la
  carpeta «files» de tu biblioteca que ningún documento usa (los modificados
  en la última hora no aparecen). **Abrir** muestra un PDF, una imagen o un
  archivo de texto (los demás se descargan), **Añadir a la biblioteca** crea
  un documento nuevo con él, y **Quitar** (o **Quitar todos**) lo saca de la
  carpeta «files». Un archivo .txt no tiene **Añadir a la biblioteca**, porque
  casi siempre es el archivo de búsqueda de un documento que ya no existe; si
  aun así quieres añadirlo, arrástralo a la página. Los archivos quitados no
  se borran: van a la carpeta oculta .removed de la biblioteca, y nada la
  vacía. En una biblioteca sincronizada, quitar un archivo también lo quita en
  el hub y en tus otros dispositivos.
- **Campos personalizados** — además de los campos integrados, puedes
  añadir los tuyos propios (Autor, Pagado, Reembolsable, lo que
  necesiten tus documentos) directamente desde el formulario de captura
  o edición, por tipo de documento.
- **Recordatorios** — dale a un campo personalizado el tipo "Reminder"
  (fecha de renovación, fin de garantía, lo que necesite un seguimiento),
  y Dossiary te avisará cuando venza — automáticamente al abrir la
  biblioteca, o cuando quieras con el botón "🔔 Check reminders" de la
  barra de herramientas, con la opción de posponerlo si aún no quieres
  ocuparte de él. Para un recordatorio rápido sin configurar ningún
  campo, haz clic derecho sobre cualquier documento y elige "Add
  reminder". Nada se ejecuta en segundo plano — Dossiary solo comprueba
  cuando realmente lo abres o pulsas el botón.

- **Una biblioteca por año** — al crear una biblioteca nueva, "Copiar la
  configuración de" la inicia con los campos personalizados, tipos de
  documento, descripciones de campos, colecciones inteligentes y ajustes
  de otra biblioteca. Sus documentos se quedan donde están.

## ¿Y ahora qué?

- ¿Tienes curiosidad por saber cómo almacena realmente Dossiary tus
  datos, o quieres ver la lista completa de funciones y sus casos
  especiales? Consulta el [README](README.md) técnico.
- ¿Estás migrando desde una biblioteca antigua de Mariner Paperless?
  Consulta [MIGRATION.md](MIGRATION.md) — es un paso de conversión único
  que esta guía no cubre.
