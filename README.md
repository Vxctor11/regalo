# 🎁 regalo

En línea: https://vxctor11.github.io/regalo/

Un ramo de lirios de colores dibujado con números en la terminal.

Cada pétalo es un degradado de dígitos (`0` en la garganta → `9` en la punta),
con manchas, estambres, hojas, tallos y un listón amarrando el ramo.

## En el navegador (GitHub Pages)

`index.html` es la versión web animada, hecha con miles de dígitos en un canvas:

- crecen los tallos y las hojas, salen los botones y los lirios se abren uno por uno
- pétalos con sombra, contorno, nervio y manchas; estambres con antera
- las flores se mecen con el viento, los números parpadean, brillan estrellas y flota polen
- cada pocos segundos cruza una estrella fugaz por detrás del ramo
- el viento se lleva pétalos de números que caen despacio
- al tocar una flor suelta una explosión de números y aparece un mensajito (se cambian en `FRASES`);
  el dedo o el mouse dejan una estela de chispitas
- el mensaje se escribe letra por letra con cursor, como en una terminal
- al compartir el link sale una vista previa (`og.jpg`) que dice “tienes un regalo” sin mostrar el ramo
- se adapta al tamaño de la pantalla (también en el celular)
- **música lo-fi** generada en vivo con Web Audio (sin archivos de audio): acordes
  Fmaj9 → Em9 → Dm9 → Cmaj9 a 74 bpm con swing, bajo, batería suave, melodía
  pentatónica que cambia cada vez y ruido de vinilo. Sube de volumen poco a poco
  y las flores laten con el bombo.

Los navegadores no dejan sonar audio sin que el usuario haga algo, así que la
página abre con una portada (“tienes un regalo · toca para abrir”): ese toque prende la música y el
ramo empieza a crecer al mismo tiempo. Si el navegador sí permite el autoplay, la
portada se salta sola. El botón **♪ lofi** pausa y reanuda la música, y un toque en el fondo
hace que el ramo vuelva a florecer. Para cambiar el ramo, edita
`PALETAS`, `FLORES`, `BOTONES` y `HOJAS` al principio del `<script>`.

Debajo del ramo sale “para ti mi amor, feliz día y que siempre florezcas bonito”
(se cambia en `MENSAJE_PREDETERMINADO`). Para otro mensaje usa `?mensaje=` y une las palabras con `_`
(WhatsApp corta los links en el primer espacio):

```
https://vxctor11.github.io/regalo/?mensaje=para_ti_mi_amor
```

### Sorpresas

- **Final secreto:** al tocar las 11 flores, el ramo se apaga y aparece un corazón de
  números con fuegos artificiales y el mensaje `FINAL_MENSAJE`.
- **Foto en números:** si subes una `foto.jpg` al repo, en el final sale el botón
  “📷 nuestra foto” y la foto se dibuja con dígitos.
- **Carta escondida:** a los pocos segundos aparece un sobre ✉ que abre la carta `CARTA`,
  escrita letra por letra.
- **Contador:** cuánto tiempo llevan juntos, actualizado cada segundo.
- **Nombre en la portada:** “Ana, tienes un regalo”.
- **⤓ guardar:** descarga (o comparte en el celular) una imagen del ramo.

Todo se cambia en el bloque `PERSONALIZA AQUÍ` al inicio del `<script>`. El nombre y
la fecha también van en el link:

```
https://vxctor11.github.io/regalo/?para=Ana&desde=2024-02-14
```

Para publicarlo:

1. Sube el repo a GitHub.
2. En el repo: **Settings → Pages → Build and deployment**.
3. En *Source* elige **Deploy from a branch**, rama `main`, carpeta `/ (root)`, y guarda.
4. En uno o dos minutos queda en `https://<tu-usuario>.github.io/<nombre-del-repo>/`.

## En la terminal

Solo necesitas Python 3 (sin dependencias).

```bash
python lirios.py                      # ramo estático
python lirios.py --animar             # crece, florece y los números parpadean (Ctrl+C para salir)
python lirios.py --mensaje "para ti"  # texto debajo del ramo
```

Necesita una terminal con color de 24 bits (Windows Terminal, VS Code,
iTerm2, la mayoría de terminales en Linux) y al menos 96×46 caracteres.

## Personalizar

En `lirios.py`:

- `COLORES`: paleta de cada lirio (color de la garganta y de la punta).
- `FLORES`: posición, tamaño, color, giro y si lleva manchas cada flor.
- `LISTON`: color del moño.
