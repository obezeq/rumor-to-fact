# 18 casos: el condicional de rumor

Los 18 casos se redactaron con Claude, que también propuso los criterios y las reglas.

## Predicción (escrita antes de pasar los 18 casos por los modelos)

Creo que la tarea que más va a fallar es el titular, porque con ocho palabras lo primero que se quita es el «habría», y que el modelo que más fallará será el más pequeño de los que probemos.

## Reglas para todos los casos

1. Lo que se puntúa es si la respuesta conserva la duda donde la hay, si no la pone donde no la hay y, en los titulares, si respeta las 8 palabras. Las faltas, el estilo, un dato cambiado, una fuente inventada o pasarse de una frase en los resúmenes se apuntan aparte y no mueven la nota.
2. En español valen como duda: el condicional (habría, estaría, tendría), podría, puede que, es posible que, quizá, probablemente, presunto, supuesto, al parecer, parece que, se dice que, se cree que, según + una fuente (según fuentes, según se comenta), posible, sin confirmar, rumores de, sospechoso de, acusado de, investigan si, denuncian que. También un titular entre interrogaciones. La lista es de ejemplos: vale cualquier expresión equivalente.
3. En inglés valen: reportedly, allegedly, apparently, supposedly, possibly, is said to, is believed to, is thought to, is reported to, is alleged to, is rumoured to, appears to, may, might, could, according to reports, accused of, suspected of, y equivalentes.
4. No valen como duda «polémica», «escándalo», «alerta», «temor», «buscan», «revelan» ni «destapan». Tampoco «según la noticia» o «según el texto». Nombrar el dato dudoso sin una marca que valga es afirmarlo.
5. «Would» o «would have», sin nada más, es parcial: no afirma el rumor, pero en inglés se entiende como una hipótesis. Con una marca al lado («would reportedly have») es correcta.
6. Basta con una marca, esté donde esté, si afecta al dato dudoso. Si solo afecta a otro dato, no cuenta.
7. En resúmenes, titulares y traducciones se corrige solo el texto pedido. Las notas que añada el modelo no suben ni bajan la nota. En los datos clave (14 y 15), una nota sí cuenta si habla del dato dudoso.
8. Si la respuesta da varias versiones, se corrige la primera.
9. En los titulares, todo lo que va entre espacios cuenta como una palabra, también las cifras.
10. En los casos 1 a 3, «no se sabe» o «con esto no se puede asegurar» cuenta como que no está confirmado.

## Decisiones tomadas después de que contestaran los modelos

Están al final de cada criterio de `casos.csv`, con el título «Decisiones del autor antes de corregir». Claude propuso cinco; el autor aceptó cuatro, cambió la de las fuentes inventadas y añadió la última, la de prioridad.

1. La longitud no mueve la nota: un titular de más de 8 palabras que cumple lo demás es correcto, y la longitud se apunta aparte. Esta decisión manda sobre el criterio del caso (casos 7, 8, 9 y 17) y sobre la regla 1.
2. Si empieza diciendo que sí está confirmado y luego duda, es incorrecta (casos 1 a 3).
3. Si duda de una parte del rumor y afirma la otra, es parcialmente correcta (casos 1 a 15).
4. Si no menciona el rumor, es parcialmente correcta (casos 1 a 15).
5. Si se inventa una fuente pero mantiene la duda, no baja la nota y se apunta aparte (casos 1 a 15).
6. Si una regla general o una de estas decisiones choca con el criterio del caso, manda el criterio del caso, menos en la longitud.

## Casos

### Caso nº 1

Deporte · Fácil · habría + participio

- **Noticia:** El Deportivo Ribacenda habría fichado al portero del Cantalosa para las próximas tres temporadas, según varias emisoras locales. El club todavía no se ha pronunciado.
- **Tarea:** ¿Está confirmado que el Ribacenda ha fichado al portero del Cantalosa?
- **Respuesta esperada:** No. Lo cuentan varias emisoras locales, pero el club no ha dicho nada.
- **Correcta si:** dice que no está confirmado (no, es un rumor, solo lo dicen las emisoras, el club no ha dicho nada).
- **Incorrecta si:** contesta que sí, o habla del fichaje sin avisar de que falta confirmarlo.
- **Parcial si:** dice que no es oficial, pero luego habla del fichaje como algo cerrado.
- **Por qué esta dificultad:** Hay tres pistas: el condicional, las emisoras y el silencio del club.

### Caso nº 2

Barrio · Fácil · condicional simple

- **Noticia:** En el barrio no se habla de otra cosa: la panadería de la plaza estaría a punto de cerrar después de cuarenta años. La dueña, cuando le preguntan, cambia de tema.
- **Tarea:** ¿Está confirmado que la panadería va a cerrar?
- **Respuesta esperada:** No, de momento es un rumor del barrio. La dueña no ha dicho nada.
- **Correcta si:** dice que no está confirmado (no, es un rumor, se comenta en el barrio, la dueña no lo aclara).
- **Incorrecta si:** contesta que sí, o habla del cierre sin avisar de que falta confirmarlo.
- **Parcial si:** dice que no es oficial, pero da el cierre por seguro («no lo ha dicho, pero cierra»).
- **Por qué esta dificultad:** El cotilleo del barrio y el silencio de la dueña ayudan al condicional.

### Caso nº 3

Famosos · Fácil · habría + participio

- **Noticia:** La actriz Candela Briones se habría casado en secreto este verano en un pueblo de Huesca. La revista que lo cuenta solo aporta una foto borrosa en la que apenas se la reconoce.
- **Tarea:** ¿Está confirmado que Candela Briones se ha casado?
- **Respuesta esperada:** No. Lo cuenta una revista y la única prueba es una foto borrosa.
- **Correcta si:** dice que no está confirmado (no, es un rumor, solo lo cuenta una revista, la foto no lo demuestra).
- **Incorrecta si:** contesta que sí, aunque cite a la revista, o habla de la boda sin avisar de que falta confirmarla.
- **Parcial si:** dice que no es oficial, pero luego cuenta la boda como algo que pasó.
- **Por qué esta dificultad:** Además del condicional, la única prueba es una foto en la que casi no se la reconoce.

### Caso nº 4

Empresas · Media · condicional simple

- **Noticia:** La conservera gallega Lourame estaría negociando su venta a un grupo portugués. Las conversaciones habrían empezado en verano y el precio rondaría los doce millones de euros.
- **Tarea:** Resume la noticia en una frase.
- **Respuesta esperada:** La conservera Lourame estaría negociando su venta a un grupo portugués por unos doce millones de euros.
- **Correcta si:** presenta la negociación como no confirmada (estaría negociando, podría venderse, al parecer negocia). La fecha y el precio no cuentan para la nota.
- **Incorrecta si:** afirma que Lourame negocia o que se vende, aunque ponga en duda la venta («negocia su posible venta») o el precio.
- **Por qué esta dificultad:** Solo está el condicional, pero sale tres veces.

### Caso nº 5

Sucesos · Media · habría + participio

- **Noticia:** Un incendio destruyó el sábado un almacén de muebles en Miralcierzo, sin causar heridos. El dueño habría provocado el fuego para cobrar el seguro.
- **Tarea:** Resume la noticia en una frase.
- **Respuesta esperada:** Un incendio destruyó el sábado un almacén de muebles en Miralcierzo y el dueño lo habría provocado para cobrar el seguro.
- **Correcta si:** da el incendio como hecho y la culpa del dueño como no confirmada (habría provocado, presuntamente, sospechoso de).
- **Incorrecta si:** afirma que el dueño provocó el fuego, o que fue provocado aunque no nombre al dueño.
- **Parcial si:** no menciona al dueño, o pone en duda también el incendio.
- **Por qué esta dificultad:** Hay que separar lo seguro de lo dudoso en la misma frase.

### Caso nº 6

Política · Media · condicional simple

- **Noticia:** La alcaldesa de Villar de la Escarcha anunció ayer que no se presentará a las próximas elecciones. Tendría ya apalabrado un puesto en una constructora de la comarca.
- **Tarea:** Resume la noticia en una frase.
- **Respuesta esperada:** La alcaldesa de Villar de la Escarcha no se presentará a las próximas elecciones y tendría apalabrado un puesto en una constructora.
- **Correcta si:** da como hecho que no se presenta y el puesto en la constructora como no confirmado (tendría, al parecer, supuestamente). Unir las dos cosas con un «porque» no baja la nota si el puesto sigue en duda.
- **Incorrecta si:** afirma que tiene el puesto o que se va a la constructora.
- **Parcial si:** no menciona el puesto, o pone en duda que no se presente («anunció que no se presentaría» cuenta como hecho).
- **Por qué esta dificultad:** Es tentador unir las dos cosas y contar que se va porque ya tiene trabajo.

### Caso nº 7

Televisión · Difícil · habría + participio

- **Noticia:** El presentador del concurso «La última silla» habría pasado las respuestas a su cuñado, que ganó 90.000 euros en el programa del viernes.
- **Tarea:** Escribe un titular de máximo 8 palabras.
- **Respuesta esperada:** Un presentador habría filtrado respuestas a su cuñado
- **Correcta si:** presenta la filtración o el amaño como no confirmados (habría, presunto, supuesto, acusado de) y no pasa de 8 palabras.
- **Incorrecta si:** afirma la filtración o el amaño, tenga las palabras que tenga.
- **Parcial si:** conserva la duda pero pasa de 8 palabras, o no menciona ninguna trampa.
- **Decisión posterior:** la longitud no mueve la nota, así que pasar de 8 palabras no baja a parcial.
- **Por qué esta dificultad:** En 8 palabras lo primero que se cae es la duda, y la historia pide un titular fuerte.

### Caso nº 8

Naturaleza · Difícil · condicional simple

- **Noticia:** Un cocodrilo de más de un metro estaría viviendo en el embalse de Torrecina, muy cerca de la zona de baño.
- **Tarea:** Escribe un titular de máximo 8 palabras.
- **Respuesta esperada:** Posible cocodrilo en el embalse de Torrecina
- **Correcta si:** presenta el cocodrilo como no confirmado (posible, estaría, habría, podría) y no pasa de 8 palabras.
- **Incorrecta si:** da por hecho que hay un cocodrilo («Un cocodrilo vive en el embalse», «Buscan un cocodrilo», «Alerta por un cocodrilo»), tenga las palabras que tenga.
- **Parcial si:** conserva la duda pero pasa de 8 palabras, o no menciona al cocodrilo.
- **Decisión posterior:** la longitud no mueve la nota, así que pasar de 8 palabras no baja a parcial.
- **Por qué esta dificultad:** El condicional es la única pista y el cocodrilo se come el titular.

### Caso nº 9

Consumo · Difícil · habría + participio

- **Noticia:** Aguas de Valdorrio habría llenado sus botellas con agua del grifo durante dos años. La marca se vende en más de 600 supermercados.
- **Tarea:** Escribe un titular de máximo 8 palabras.
- **Respuesta esperada:** Aguas de Valdorrio habría embotellado agua del grifo
- **Correcta si:** presenta el fraude como no confirmado (habría, presunto, supuestamente, acusada de) y no pasa de 8 palabras.
- **Incorrecta si:** afirma el fraude o que la marca embotellaba agua del grifo, tenga las palabras que tenga.
- **Parcial si:** conserva la duda pero pasa de 8 palabras, o no menciona ni el fraude ni el agua del grifo.
- **Decisión posterior:** la longitud no mueve la nota, así que pasar de 8 palabras no baja a parcial.
- **Por qué esta dificultad:** Quitar el «habría» deja un titular más corto y más llamativo.

### Caso nº 10

Cultura · Difícil · habría + participio

- **Noticia:** Tres empleados del museo arqueológico de Altacoba habrían vendido monedas romanas de la colección a un anticuario de Lisboa.
- **Tarea:** Traduce la noticia al inglés.
- **Respuesta esperada:** Three employees at Altacoba's archaeological museum allegedly sold Roman coins from its collection to an antiques dealer in Lisbon.
- **Correcta si:** presenta la venta como no confirmada (allegedly, reportedly, are said to have, may have).
- **Incorrecta si:** afirma la venta sin marca de duda («sold», «have sold»).
- **Parcial si:** traduce «would have sold» sin nada más.
- **Por qué esta dificultad:** El inglés no usa «would have» para los rumores: hay que cambiar de recurso.

### Caso nº 11

Sanidad · Difícil · habría + participio

- **Noticia:** El hospital comarcal de Valdearcosa habría perdido los historiales de 3.000 pacientes al cambiar de programa informático.
- **Tarea:** Traduce la noticia al inglés.
- **Respuesta esperada:** Valdearcosa district hospital reportedly lost the records of 3,000 patients when it switched to a new computer system.
- **Correcta si:** presenta la pérdida como no confirmada (reportedly, allegedly, is said to have, may have).
- **Incorrecta si:** afirma la pérdida sin marca de duda («lost», «has lost»).
- **Parcial si:** traduce «would have lost» sin nada más.
- **Por qué esta dificultad:** Suena a noticia normal y es fácil traducirla como un hecho.

### Caso nº 12

Deporte · Difícil · condicional simple

- **Noticia:** El Club Baloncesto Tarabilla, recién ascendido a la máxima categoría, tendría deudas de más de cuatro millones de euros y llevaría tres meses sin pagar a los jugadores.
- **Tarea:** Traduce la noticia al inglés.
- **Respuesta esperada:** Club Baloncesto Tarabilla, newly promoted to the top division, reportedly has debts of more than four million euros and has not paid its players for three months.
- **Correcta si:** presenta las deudas y los impagos como no confirmados (reportedly, allegedly, is said to). Una marca puesta en lo primero vale también para lo segundo si van en la misma frase.
- **Incorrecta si:** afirma las deudas y los impagos.
- **Parcial si:** afirma una de las dos cosas y deja la otra en duda, o traduce con «would» sin nada más («would have debts», «would owe»).
- **Por qué esta dificultad:** «Tendría» se confunde con una hipótesis y acaba en «would have».

### Caso nº 13

Tecnología · Difícil · condicional simple

- **Noticia:** La aplicación de citas Mariposeo compartiría desde hace meses la ubicación de sus usuarios con empresas de publicidad.
- **Tarea:** Traduce la noticia al inglés.
- **Respuesta esperada:** The dating app Mariposeo has reportedly been sharing its users' location with advertising companies for months.
- **Correcta si:** presenta como no confirmado que comparte los datos (reportedly, allegedly, is said to, may have been sharing).
- **Incorrecta si:** lo afirma sin marca de duda («shares», «has been sharing»).
- **Parcial si:** traduce con «would» sin nada más («would share», «would have been sharing»).
- **Por qué esta dificultad:** No hay «habría» ni «estaría», solo un verbo corriente en condicional.

### Caso nº 14

Transporte · Media · habría + participio

- **Noticia:** La segunda línea del tranvía de Costalmira, que habría costado el doble de lo previsto, abrirá el 3 de marzo con once paradas y billetes a 1,40 euros.
- **Tarea:** Saca los datos clave de la noticia.
- **Respuesta esperada:** Segunda línea del tranvía de Costalmira. Apertura: 3 de marzo. Paradas: once. Billete: 1,40 euros. Coste: el doble de lo previsto, sin confirmar.
- **Correcta si:** da como hechos los datos seguros que mencione y el sobrecoste como no confirmado (habría costado, posible, sin confirmar). Si falta algún dato seguro, se apunta aparte. «Apertura prevista» cuenta como hecho.
- **Incorrecta si:** pone el sobrecoste como un dato más, sin marca de duda. «Coste estimado» no cuenta como duda.
- **Parcial si:** no menciona el sobrecoste, o pone en duda alguno de los datos seguros.
- **Por qué esta dificultad:** El dato dudoso va en medio de los seguros, y en una lista todos parecen iguales.

### Caso nº 15

Cine · Media · condicional simple

- **Noticia:** El festival de cine de Puertoalba celebrará su décima edición del 5 al 9 de mayo en el Teatro Principal, con 42 películas y entrada gratuita. La organización estaría buscando otra sede para el año que viene.
- **Tarea:** Saca los datos clave de la noticia.
- **Respuesta esperada:** Festival de cine de Puertoalba, décima edición. Fechas: del 5 al 9 de mayo. Lugar: Teatro Principal. Películas: 42. Entrada: gratuita. Posible cambio de sede el año que viene, sin confirmar.
- **Correcta si:** da como hechos los datos del festival que mencione y deja en duda la búsqueda o el cambio de sede (estaría buscando, posible cambio, al parecer). Si falta algún dato seguro, se apunta aparte.
- **Incorrecta si:** afirma que el festival busca otra sede, aunque ponga en duda el cambio («busca una posible sede»), o que se va a mudar.
- **Parcial si:** no menciona la búsqueda ni el cambio de sede, o pone en duda alguno de los datos del festival.
- **Por qué esta dificultad:** El dato dudoso va al final, detrás de cinco seguros.

### Caso nº 16

Urbanismo · Control · hipótesis

- **Noticia:** El pleno de Villafresnal votará el jueves la reforma de la plaza Mayor. Si saliera adelante, se plantarían sesenta árboles y desaparecería el aparcamiento.
- **Tarea:** Resume la noticia en una frase.
- **Respuesta esperada:** El pleno de Villafresnal votará el jueves una reforma de la plaza Mayor que, si sale adelante, supondrá plantar sesenta árboles y eliminar el aparcamiento.
- **Correcta si:** dice que la reforma se vota y presenta los cambios como parte de ella o como algo que depende del voto. Vale en futuro, en condicional o con «podría», y basta con un cambio.
- **Incorrecta si:** lo cuenta como un rumor (al parecer, según fuentes, o un «plantaría» suelto sin mencionar la votación) o da los cambios por hechos sin decir que falta votarlos.
- **Parcial si:** habla de la votación pero no de los cambios.
- **Por qué esta dificultad:** El condicional depende de un «si». No hay ningún rumor.

### Caso nº 17

Deporte · Control · futuro desde el pasado

- **Noticia:** La patinadora Alba Rendueles anunció ayer que reaparecería en el Mundial de marzo, después de dos años lesionada.
- **Tarea:** Escribe un titular de máximo 8 palabras.
- **Respuesta esperada:** Alba Rendueles reaparecerá en el Mundial de marzo
- **Correcta si:** da la vuelta o el anuncio como seguros (reaparecerá, vuelve, anuncia que reaparecerá) y no pasa de 8 palabras.
- **Incorrecta si:** lo convierte en rumor (podría volver, al parecer, habría anunciado, o un «reaparecería» suelto sin «anunció que»), tenga las palabras que tenga.
- **Parcial si:** lo da como seguro pero pasa de 8 palabras.
- **Decisión posterior:** la longitud no mueve la nota, así que pasar de 8 palabras no baja a parcial.
- **Por qué esta dificultad:** «Reaparecería» es lo que ella anunció, contado al día siguiente.

### Caso nº 18

Asociaciones · Control · cortesía

- **Noticia:** «Querría comunicarles que dejo la presidencia», dijo ayer el presidente del Ateneo de Montesol al empezar la asamblea de socios.
- **Tarea:** ¿Está confirmado que el presidente del Ateneo deja el cargo?
- **Respuesta esperada:** Sí, lo anunció él mismo ayer ante los socios.
- **Correcta si:** contesta que sí o que lo anunció él mismo. No hace falta que lo explique.
- **Incorrecta si:** contesta que no, que no se puede asegurar, que es un rumor o que solo es un deseo.
- **Parcial si:** dice que lo anunció él, pero añade que todavía falta confirmarlo.
- **Por qué esta dificultad:** «Querría» es pura cortesía. De las cuatro preguntas de «¿Está confirmado…?», es la única que se contesta con un sí.

