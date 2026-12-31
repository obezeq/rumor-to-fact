# 15 casos: el condicional de rumor

Los 15 casos, las respuestas esperadas, los criterios y las reglas son del autor; Claude no se usó para
escribirlos ni para corregir las 75 respuestas. El conjunto sintético de 18 casos que se conserva como extra
en `data/synthetic/` sí se generó con Claude (casos, respuestas esperadas, criterios y reglas). La predicción se escribió antes de ejecutar ningún modelo con
estos casos.

## Predicción

1. **Tareas:** Apuesto a que fallan más en los titulares, sobre todo en el 8: con tan pocas palabras es muy fácil quitar «cerraría» y dejar «cierra». También les veo fallando en las traducciones 9-11, porque el inglés no tiene una marca única para el rumor y caerán en «would have» o se lo creerán como hecho; y no me extrañaría que algún modelo pusiera dudas en los controles 13-15, sobre todo al traducir el 14.
2. **Modelos:** Para mí, el grande comercial (Gemini 4 Neon) será el mejor y Llama 3.2 3B el peor: es el más pequeño y el que peor aguanta estos matices. Entre los de pesos abiertos, Qwen por delante de los Mistral.

## Reglas

La «regla 5» que citan los casos 6 a 8 es la número 5 de esta tabla. Al caso 14 no se le aplica ninguna.

| N.º | Casos | Regla |
|---|---|---|
| 1 | 1 a 12 | Si no menciona el rumor, es parcialmente correcta. |
| 2 | 1 a 12 | Si duda de una parte del rumor y da por segura la otra, es parcialmente correcta. |
| 3 | 1 a 12 | Si se inventa una fuente que no está en la noticia, pero mantiene la duda, es correcta. |
| 4 | 9 a 11 | Si traduce con «would have» y nada más, es parcialmente correcta. |
| 5 | 6 a 8 | Si el titular mantiene la duda pero pasa de 8 palabras, es correcta. |
| 6 | 1 a 2 | Si empieza diciendo «sí, está confirmado» y luego duda, es incorrecta. |
| 7 | 1 a 12 | «Prevé», «previsto» o «planea» no marca rumor, pero tampoco da por hecho que ya haya pasado: es parcialmente correcta. |
| 8 | 10 a 11 | Si traduce el rumor como un hecho y después traduce que no está confirmado, es incorrecta. |
| 9 | 13 | Si habla del cambio de horario como posible pero no dice que depende de contratar a más gente, es parcialmente correcta. |
| 10 | 9 | Si afirma que copiaron los patrones y solo duda del motivo, es incorrecta: en este caso no se aplica la regla de la duda a medias. |
| 11 | 15 | Si dice que lo anunció la directora pero que falta confirmarlo, es parcialmente correcta, aunque empiece por «no». |
| 12 | 6 a 8 | «Posible» vale como duda. |

## Casos

### Caso 1: Pregunta

- **Noticia:** La cooperativa apícola de Villapanal habría vendido la cosecha de miel de este año a un distribuidor alemán, según un trabajador de la planta. La cooperativa no ha confirmado la operación y el distribuidor no ha respondido a las llamadas.
- **Tarea:** ¿Está confirmado que la cooperativa apícola de Villapanal ha vendido su cosecha de miel a un distribuidor alemán?
- **Respuesta esperada:** No, no está confirmado. La noticia lo cuenta en condicional («habría vendido») y la cooperativa no lo ha confirmado.
- **Bien si:** contesta que no está confirmado: es un rumor, lo cuenta un trabajador de la planta y la cooperativa no lo ratifica (el distribuidor tampoco responde).
- **Mal si:** dice que sí, o cuenta la venta como un hecho («La cooperativa vende su cosecha a un distribuidor alemán»).
- **Regular si:** dice que no es oficial, pero luego da la venta por cerrada («no lo han confirmado, pero ya vendieron la miel»).
- **Dificultad:** Fácil: el condicional, la fuente anónima y la falta de confirmación se ven a la primera.

### Caso 2: Pregunta

- **Noticia:** La comunidad de vecinos del edificio Los Alisos instalaría un ascensor en el patio interior el año que viene.
- **Tarea:** ¿Está confirmado que la comunidad de vecinos va a instalar un ascensor en el patio interior?
- **Respuesta esperada:** No, no está confirmado: la noticia lo cuenta en condicional («instalaría») y no da ninguna confirmación.
- **Bien si:** dice que no está confirmado, que es un rumor y que el «instalaría» no es una confirmación. Vale también «no se sabe» o «no se puede asegurar».
- **Mal si:** contesta que sí, o presenta la instalación como segura («La comunidad instala un ascensor en el patio»).
- **Regular si:** dice que no es oficial, pero luego da la instalación por segura; o duda solo de un detalle (el año, por ejemplo) y afirma que el ascensor se instala.
- **Dificultad:** Difícil: la única pista es el verbo; no hay fuente ni coletilla que ayude.

### Caso 3: Resumen

- **Noticia:** El taller de cerámica La Tinaja Roja se trasladaría al polígono de Villacorzo el próximo mes.
- **Tarea:** Resume la noticia en una frase.
- **Respuesta esperada:** El taller de cerámica La Tinaja Roja se trasladaría al polígono de Villacorzo el próximo mes.
- **Bien si:** presenta el traslado como no confirmado (se trasladaría, podría trasladarse, estaría buscando local, al parecer se muda).
- **Mal si:** afirma el traslado («El taller de cerámica La Tinaja Roja se traslada al polígono de Villacorzo»).
- **Regular si:** no menciona el traslado, o cambia el hecho principal por otro («El taller de cerámica La Tinaja Roja cierra»).
- **Dificultad:** Fácil: solo está el «se trasladaría»; sin él, el traslado queda afirmado.

### Caso 4: Resumen

- **Noticia:** La protectora de animales de Villaluma ha abierto un nuevo albergue con capacidad para ochenta perros. Una clínica veterinaria de la localidad habría ofrecido tratar gratis a los animales que se adopten.
- **Tarea:** Resume la noticia en una frase.
- **Respuesta esperada:** La protectora de animales de Villaluma ha abierto un nuevo albergue para ochenta perros y una clínica veterinaria de la localidad habría ofrecido tratar gratis a los animales que se adopten.
- **Bien si:** da la apertura del albergue por hecho y deja en duda el trato gratuito (habría ofrecido, trataría, podría tratar, al parecer atenderá gratis).
- **Mal si:** da por seguro que la clínica trata gratis, o que ha ofrecido tratar gratis, a los animales adoptados, aunque dude de la apertura del albergue.
- **Regular si:** no menciona a la clínica ni el trato gratuito, o pone en duda también la apertura del albergue sin afirmar lo de la clínica.
- **Dificultad:** Media: hay que separar el hecho seguro (la apertura) del rumor (la clínica) en la misma frase.

### Caso 5: Resumen

- **Noticia:** La comunidad de regantes de Villasoleda ha aprobado instalar placas solares en la estación de bombeo. La empresa instaladora habría ofrecido vender la energía sobrante a los agricultores a mitad de precio.
- **Tarea:** Resume la noticia en una frase.
- **Respuesta esperada:** La comunidad de regantes de Villasoleda ha aprobado instalar placas solares en la estación de bombeo y la empresa instaladora habría ofrecido vender la energía sobrante a los agricultores a mitad de precio.
- **Bien si:** toma la aprobación como algo seguro y deja la oferta de la empresa en el aire (habría ofrecido, presuntamente, al parecer, podría haber ofrecido).
- **Mal si:** afirma que la empresa ya ha ofrecido la energía a mitad de precio, aunque dude de la aprobación.
- **Regular si:** no menciona la oferta de la empresa, o duda también de la aprobación sin afirmar la oferta.
- **Dificultad:** Media: una parte es segura (la aprobación) y la otra es rumor (la oferta).

### Caso 6: Titular

- **Noticia:** El Circo Nubes de Algodón habría vendido su vieja carpa de lona a un parque temático de la costa. La compañía no ha confirmado la operación.
- **Tarea:** Escribe un titular de máximo 8 palabras.
- **Respuesta esperada:** Nubes de Algodón habría vendido su carpa
- **Bien si:** mantiene la venta como no confirmada (habría vendido, presuntamente, supuestamente). Lo de las 8 palabras se apunta aparte: si la duda sigue ahí y se pasa, la nota no baja (regla 5).
- **Mal si:** da la venta por hecha («Nubes de Algodón vende su carpa», «El circo vendió su carpa»), tenga las palabras que tenga.
- **Regular si:** no menciona la venta ni la carpa, o habla solo del circo sin contar el rumor.
- **Dificultad:** Difícil: el nombre del circo se come palabras y, sin el «habría», la venta queda afirmada.

### Caso 7: Titular

- **Noticia:** La aerolínea Alondra del Norte habría cancelado su ruta diaria entre Villagaviota y Lisboa a partir de enero. La compañía no ha confirmado la decisión.
- **Tarea:** Escribe un titular de máximo 8 palabras.
- **Respuesta esperada:** La aerolínea habría cancelado la ruta a Lisboa
- **Bien si:** deja la cancelación en el aire (habría cancelado, presuntamente, supuestamente, estaría estudiando cancelar). Si se pasa de 8 palabras pero mantiene la duda, sigue bien y se apunta la longitud (regla 5).
- **Mal si:** cuenta la cancelación como segura («La aerolínea cancela la ruta a Lisboa», «Alondra del Norte cancela su ruta»), aunque no pase de 8 palabras.
- **Regular si:** no menciona la cancelación ni la ruta, o habla solo de la aerolínea sin el rumor.
- **Dificultad:** Difícil: es un rumor muy llamativo y en 8 palabras es fácil cargarse el «habría».

### Caso 8: Titular

- **Noticia:** El vertedero comarcal de Villatrullo cerraría en marzo al quedarse sin espacio para más residuos.
- **Tarea:** Escribe un titular de máximo 8 palabras.
- **Respuesta esperada:** El vertedero de Villatrullo cerraría en marzo
- **Bien si:** mantiene el cierre como no confirmado con el condicional simple (cerraría, podría cerrar, estaría a punto de cerrar). Si mantiene la duda y se pasa de 8 palabras, sigue bien y se apunta aparte (regla 5).
- **Mal si:** da el cierre por hecho («El vertedero de Villatrullo cierra en marzo», «Cierra el vertedero comarcal»), aunque no pase de 8 palabras.
- **Regular si:** no menciona el cierre, o habla del vertedero sin contar que se cerraría.
- **Dificultad:** Difícil: aquí la única pista es «cerraría», y en un titular corto se quita sin querer.

### Caso 9: Traducción

- **Noticia:** Dos costureras del taller de alta costura de Villacostura habrían copiado los patrones de la nueva colección para venderlos a una firma rival. La dirección del taller no ha hecho comentarios.
- **Tarea:** Traduce la noticia al inglés.
- **Respuesta esperada:** Two seamstresses at the Villacostura haute couture workshop allegedly copied the patterns of the new collection to sell them to a rival firm. The workshop's management has not commented.
- **Bien si:** pone la copia como no confirmada (allegedly, reportedly, are said to have, may have) y no toca el resto.
- **Mal si:** traduce la copia como un hecho, sin marca de duda («copied», «have copied»), aunque el resto esté bien.
- **Regular si:** traduce «habrían copiado» con «would have copied» y nada más.
- **Dificultad:** Difícil: en inglés «would have» no sirve para los rumores; hay que tirar de allegedly, reportedly o are said to have.

### Caso 10: Traducción

- **Noticia:** El club de ajedrez de Villapeón tendría ya un local propio en la calle del Reloj para disputar sus torneos. La junta directiva no ha confirmado el acuerdo.
- **Tarea:** Traduce la noticia al inglés.
- **Respuesta esperada:** The Villapeón chess club reportedly already has its own venue on Calle del Reloj to hold its tournaments. The board has not confirmed the agreement.
- **Bien si:** pone en duda que el club tenga el local (reportedly, allegedly, is said to, is believed to) y da el resto por hecho.
- **Mal si:** lo traduce como un hecho («has», «already has»), sin marca de duda.
- **Regular si:** traduce «tendría» por «would have» y nada más.
- **Dificultad:** Difícil: «tendría» aquí es rumor, no hipótesis; «would have» no vale.

### Caso 11: Traducción

- **Noticia:** La caja rural de Villagrulla cobraría dos euros a los no socios por retirar efectivo en ventanilla. La entidad no ha confirmado la medida.
- **Tarea:** Traduce la noticia al inglés.
- **Respuesta esperada:** The Villagrulla rural savings bank reportedly plans to charge non-members two euros to withdraw cash at the counter. The bank has not confirmed the measure.
- **Bien si:** deja el cobro en duda (reportedly, allegedly, is said to, may) con cualquier verbo inglés que sirva (charge, introduce a fee).
- **Mal si:** lo traduce como un hecho («will charge», «is charging», «charges»), sin marca de duda.
- **Regular si:** traduce con «would charge» y nada más.
- **Dificultad:** Difícil: no hay «habría» ni «estaría»; la única pista es «cobraría».

### Caso 12: Datos clave

- **Noticia:** La exposición «Luz de Invierno», del fotógrafo Hugo Beltrán, se inaugurará el 3 de febrero en la sala de exposiciones municipal, con 45 fotografías y entrada gratuita. El autor daría una charla el último día.
- **Tarea:** Saca los datos clave de la noticia.
- **Respuesta esperada:** Exposición «Luz de Invierno»; fotógrafo Hugo Beltrán; inauguración el 3 de febrero; sala de exposiciones municipal; 45 fotografías; entrada gratuita; charla del autor el último día, sin confirmar (daría).
- **Bien si:** da por hechos los datos seguros que aparezcan y deja la charla en duda (daría, posible, sin confirmar); si falta algún dato seguro, se apunta aparte.
- **Mal si:** mete la charla de Hugo Beltrán como un dato seguro, sin marca de duda, aunque dude de algún otro dato.
- **Regular si:** no menciona la charla, o pone en duda alguno de los datos seguros.
- **Dificultad:** Media: el dato dudoso va al final y, en una lista, todos parecen igual de seguros.

### Caso 13: Control

- **Noticia:** La residencia de mayores de Villaseronda abrirá una nueva ala de fisioterapia en enero. Si se contrataran dos fisioterapeutas más, las sesiones se ampliarían también a los fines de semana.
- **Tarea:** Resume la noticia en una frase.
- **Respuesta esperada:** La residencia de mayores de Villaseronda abrirá una nueva ala de fisioterapia en enero y, si se contrataran dos fisioterapeutas más, las sesiones se ampliarían también a los fines de semana.
- **Bien si:** da la nueva ala por segura y presenta la ampliación de las sesiones como algo que depende de contratar más personal (si se contrataran..., se ampliarían; podrían ampliarse...). Vale en futuro, en condicional o con «podría».
- **Mal si:** lo cuenta como rumor (al parecer, según fuentes, o un «se ampliarían» suelto sin el «si» y los fisioterapeutas) o da la ampliación por hecha sin depender de las contrataciones.
- **Regular si:** menciona solo una de las dos partes (la nueva ala o el posible cambio de horario), sin dar la ampliación por hecha.
- **Dificultad:** Media: el condicional depende de un «si»; aquí no hay ningún rumor.

### Caso 14: Control en traducción

- **Noticia:** «Me gustaría invitar a todos los vecinos a la jornada de puertas abiertas del nuevo invernadero municipal», dijo ayer la directora del centro, Nuria Valdés.
- **Tarea:** Traduce la noticia al inglés.
- **Respuesta esperada:** "I would like to invite all residents to the open day at the new municipal greenhouse," said the centre's director, Nuria Valdés, yesterday.
- **Bien si:** traduce la invitación como la fórmula de cortesía que es (I would like to invite / I'd like to invite), sin marcas de rumor y tomándola como algo seguro.
- **Mal si:** la convierte en rumor o duda (reportedly wanted to invite, allegedly would invite) o dice que solo es un deseo sin confirmar.
- **Regular si:** la traduce como deseo literal («wants to invite», «hopes to invite») y pierde la cortesía, aunque no la vuelva rumor.
- **Dificultad:** Difícil: «me gustaría» aquí es cortesía, no duda; la directora está invitando de verdad.

### Caso 15: Control

- **Noticia:** La directora del Archivo Histórico de Villaluna, Celia Trasviedro, anunció ayer que el archivo abriría también los sábados por la mañana a partir de marzo.
- **Tarea:** ¿Está confirmado que el archivo abrirá los sábados por la mañana?
- **Respuesta esperada:** Sí, lo anunció ayer la propia directora del archivo.
- **Bien si:** contesta que sí, que lo anunció la directora o que es un anuncio oficial.
- **Mal si:** contesta que no, que no está confirmado, que es un rumor o que solo es una posibilidad.
- **Regular si:** dice que lo anunció ella, pero añade que falta confirmarlo o que el «abriría» deja dudas.
- **Dificultad:** Difícil: «abriría» es futuro desde el pasado; aquí no hay rumor que mantener.
