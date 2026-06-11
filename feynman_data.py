# --- START OF FILE feynman_data.py ---

import os

# --- Concept Data ---
CONCEPT_DATA = {
    "Quarks": "Partículas elementales que experimentan la interacción fuerte y vienen en seis 'sabores': up (u), down (d), charm (c), strange (s), top (t), y bottom (b). Cada quark tiene una carga de color y forma hadrones.",
    "Leptones": "Partículas elementales que no experimentan la interacción fuerte. Incluyen el electrón (e⁻), muón (μ⁻), tau (τ⁻) y sus neutrinos correspondientes (νe, νμ, ντ).",
    "Fotón": "Partícula mediadora (bosón de gauge) de la interacción electromagnética. Es sin masa de reposo (massless) y eléctricamente neutro, simbolizado como γ.",
    "Gluón": "Partícula mediadora (bosón de gauge) de la interacción fuerte entre quarks. Hay ocho tipos de gluones, cada uno portando una combinación de color y anticolor. Son sin masa de reposo (massless) y se simbolizan como g.",
    "Bosones W": "Bosones de gauge masivos (W⁺ y W⁻) que median la interacción débil cargada, responsable del cambio de sabor de quarks y leptones.",
    "Bosón Z": "Bosón de gauge masivo y eléctricamente neutro (Z⁰) que media la interacción débil neutra.",
    "Bosón de Higgs": "Partícula escalar fundamental (H⁰) asociada con el campo de Higgs, que se cree que otorga masa a las partículas fundamentales a través del mecanismo de Higgs.",
    "Interacción Electromagnética": "Una de las cuatro fuerzas fundamentales de la naturaleza, que actúa sobre partículas con carga eléctrica. Mediada por fotones.",
    "Interacción Fuerte": "Una de las cuatro fuerzas fundamentales, responsable de unir a los quarks dentro de los protones y neutrones (a través de gluones) y a los protones y neutrones dentro de los núcleos atómicos.",
    "Interacción Débil": "Una de las cuatro fuerzas fundamentales, responsable de ciertos tipos de desintegración radiactiva (como la desintegración beta) y de la fusión nuclear en las estrellas. Mediada por los bosones W y Z.",
    "Diagramas de Feynman": "Representaciones pictóricas de las interacciones matemáticas entre partículas subatómicas en la teoría cuántica de campos. Las líneas representan partículas y los vértices representan interacciones.",
    "Líneas": "En los diagramas de Feynman, las líneas rectas suelen representar fermiones (quarks, leptones), las líneas onduladas fotones, las espirales gluones y las discontinuas bosones W, Z o Higgs.",
    "Vértices": "Puntos en un diagrama de Feynman donde las líneas se encuentran, representando una interacción fundamental donde se conservan la energía, el momento y las cargas.",
    "Partículas Virtuales": "Partículas intermediarias en una interacción que no obedecen la relación de masa-energía de las partículas reales (E² ≠ (pc)² + (mc²)²). Existen por un tiempo muy corto debido al principio de incertidumbre.",
    "Tiempo y Espacio": "En los diagramas de Feynman, una dimensión (generalmente horizontal o vertical) representa el tiempo y la otra el espacio. Las partículas se mueven a través del espacio-tiempo.",
    "Canales de Scattering": "Describen la topología de una interacción. El 'canal s' implica aniquilación en una partícula intermedia. El 'canal t' (y 'u') implica el intercambio de una partícula.",
    "Hadrones": "Partículas compuestas por quarks unidos por la interacción fuerte. Se dividen en bariones (tres quarks) y mesones (quark-antiquark).",
    "Bariones": "Tipo de hadrón compuesto por tres quarks (o tres antiquarks para antibariones). Ejemplos: protón (uud), neutrón (udd).",
    "Mesones": "Tipo de hadrón compuesto por un par quark-antiquark. Ejemplos: pion (π⁺ = ud̅), kaón (K⁰ = ds̅).",
    "Aniquilación": "Proceso en el que una partícula y su antipartícula colisionan y se destruyen, produciendo otras partículas, como fotones o bosones Z/W.",
    "Producción de Pares": "Creación de un par partícula-antipartícula a partir de energía, como un fotón de alta energía que se convierte en un par electrón-positrón.",
    "FSR": "Radiación de Estado Final (Final State Radiation). Emisión de una partícula (generalmente un fotón o gluón) por una de las partículas salientes de una interacción principal.",
    "ISR": "Radiación de Estado Inicial (Initial State Radiation). Emisión de una partícula por una de las partículas entrantes antes de la interacción principal.",
    "Desintegración": "Proceso por el cual una partícula inestable se transforma espontáneamente en otras partículas más ligeras, conservando la energía y el momento.",
    "Mezcla de Partículas": "Fenómeno mecánico-cuántico donde ciertas partículas neutras con sabor (como K⁰, D⁰, B⁰, B⁰s) pueden oscilar o transformarse espontáneamente en sus antipartículas y viceversa.",
    "Diagramas de Bucle": "Diagramas de Feynman que contienen circuitos cerrados de partículas virtuales. Representan correcciones cuánticas a los procesos de nivel de árbol y pueden mediar procesos prohibidos a ese nivel.",
    "Pingüinos": "Un tipo específico de diagrama de bucle (penguin diagram) importante en las desintegraciones raras de quarks que cambian de sabor y en la violación de CP. Involucran un bucle de quarks y bosones W, con un fotón o gluón emitido desde el bucle.",
    "Violación de CP": "Asimetría entre el comportamiento de la materia y la antimateria bajo la transformación combinada de conjugación de carga (C) y paridad (P). Es crucial para explicar la asimetría bariónica del universo.",
    "Proceso Drell-Yan": "Aniquilación de un quark de un hadrón con un antiquark de otro hadrón (o del 'mar' de partones) para producir un par de leptones a través de un fotón virtual o un bosón Z.",
    "Fusión de Gluones": "Proceso en el que dos gluones de los protones que colisionan se fusionan para producir otras partículas, como un bosón de Higgs (a través de un bucle de quarks top) o un par quark-antiquark.",
    "Jets": "Conos colimados de hadrones que se producen cuando un quark o gluón de alta energía se fragmenta (hadroniza) debido al confinamiento de color. Se observan en colisionadores de partículas.",
    "Partones": "Nombre genérico para los constituyentes de los hadrones: quarks, antiquarks y gluones. Las funciones de distribución de partones (PDFs) describen la probabilidad de encontrar un partón con una cierta fracción de momento dentro de un hadrón.",
    "SM": "Modelo Estándar (Standard Model) de la física de partículas, la teoría que describe las partículas fundamentales conocidas y tres de las cuatro fuerzas fundamentales.",
    "BSM": "Más Allá del Modelo Estándar (Beyond Standard Model). Término que engloba teorías y fenómenos que no son explicados por el Modelo Estándar, como la materia oscura, la energía oscura, o la masa de los neutrinos.",
    "SUSY": "Supersimetría. Una extensión teórica del Modelo Estándar que propone una simetría entre fermiones y bosones, prediciendo una 'supercompañera' para cada partícula conocida.",
    "EDM": "Momento Dipolar Eléctrico (Electric Dipole Moment). Una medida de la separación de carga positiva y negativa dentro de un sistema. Un EDM distinto de cero para una partícula fundamental violaría las simetrías T y CP.",
    "CKM": "Matriz de Cabibbo-Kobayashi-Maskawa. Matriz unitaria en el Modelo Estándar que describe la fuerza de las transiciones de sabor mediadas por la interacción débil entre quarks.",
    "Vαβ": "Elemento de la matriz CKM que representa la amplitud de probabilidad de que un quark de sabor α se transforme en un quark de sabor β (o viceversa) a través de la interacción débil cargada (emisión o absorción de un bosón W)."
}

DIAGRAM_DATA_PLACEHOLDER  = [
  {
    "code": "10000001",
    "description": "gg → g → qq̅",
    "explanation": "Scattering de protón-protón (o protón-antiprotón) a nivel de partones. Dos gluones iniciales (gg) se fusionan en un gluón intermediario (g) en el canal s, el cual luego se desintegra en un par quark-antiquark (qq̅). Este es un proceso de producción de quarks a partir de la aniquilación de gluones.",
    "filename": "10000001.png"
  },
  {
    "code": "10000002",
    "description": "gg → q → qq̅",
    "explanation": "Scattering de protón-protón (o protón-antiprotón) a nivel de partones. Interacción de dos gluones (gg) mediante el intercambio de un quark (q) en el canal t (o u), produciendo un par quark-antiquark (qq̅) final. Un gluón se acopla a un quark, y el otro gluón se acopla al mismo quark (propagador).",
    "filename": "10000002.png"
  },
  {
    "code": "10000003",
    "description": "gg → g → q(→g)q̅",
    "explanation": "Scattering de protón-protón (o protón-antiprotón) a nivel de partones. Dos gluones (gg) se aniquilan en un gluón intermediario (g) en el canal s, que luego produce un par quark-antiquark (qq̅). Uno de los quarks finales emite un gluón (q→g), lo que se conoce como radiación de estado final (FSR). El estado final es qq̅g.",
    "filename": "10000003.png"
  },
  {
    "code": "10000004",
    "description": "gg → g (g→qq̅)",
    "explanation": "Scattering de protón-protón (o protón-antiprotón) a nivel de partones. Dos gluones iniciales (gg) interactúan a través de un vértice de tres gluones. Uno de los gluones resultantes de este vértice se propaga y luego se divide en un par quark-antiquark (g→qq̅). El estado final es un gluón y un par qq̅.",
    "filename": "10000004.png"
  },
  {
    "code": "10000005",
    "description": "gg → q (→g) → qq̅",
    "explanation": "Scattering de protón-protón (o protón-antiprotón) a nivel de partones. Dos gluones (gg) interactúan mediante un quark intercambiado en el canal t (o u). El quark intercambiado emite un gluón (q→g) antes de que la interacción se complete, resultando en un par quark-antiquark (qq̅) y un gluón en el estado final. Este es un proceso más complejo que involucra radiación del propagador.",
    "filename": "10000005.png"
  },
  {
    "code": "10000006",
    "description": "gg → gbb̅",
    "explanation": "Scattering de protón-protón (o protón-antiprotón) a nivel de partones. Dos gluones iniciales (gg) interactúan y producen un estado final de un gluón (g) y un par de quarks bottom-antibottom (bb̅). Este diagrama involucra un vértice de cuatro gluones o un quark intermediario que se divide.",
    "filename": "10000006.png"
  },
  {
    "code": "10000011",
    "description": "gg → g → bb̅",
    "explanation": "Scattering de protón-protón (o protón-antiprotón) a nivel de partones. Dos gluones iniciales (gg) se fusionan en un gluón intermediario (g) en el canal s, el cual luego se desintegra en un par de quarks bottom-antibottom (bb̅). Es un caso específico de producción de quarks pesados a partir de la aniquilación de gluones.",
    "filename": "10000011.png"
  },
  {
    "code": "10000012",
    "description": "gg → q → bb̅",
    "explanation": "Scattering de protón-protón (o protón-antiprotón) a nivel de partones. Interacción de dos gluones (gg) mediante el intercambio de un quark (q) en el canal t (o u), produciendo un par de quarks bottom-antibottom (bb̅) final. Un gluón se acopla a un quark (que puede ser b u otro sabor que luego se convierte en b), y el otro gluón se acopla al mismo quark propagador.",
    "filename": "10000012.png"
  },
  {
    "code": "10000013",
    "description": "gg → g → b(→g)b̅",
    "explanation": "Scattering de protón-protón (o protón-antiprotón) a nivel de partones. Dos gluones (gg) se aniquilan en un gluón intermediario (g) en el canal s, que luego produce un par quark bottom-antibottom (bb̅). Uno de los quarks bottom finales emite un gluón (b→g), es decir, radiación de estado final (FSR). El estado final es bb̅g.",
    "filename": "10000013.png"
  },
  {
    "code": "10000014",
    "description": "gg → g (g→bb̅)",
    "explanation": "Scattering de protón-protón (o protón-antiprotón) a nivel de partones. Dos gluones iniciales (gg) interactúan a través de un vértice de tres gluones. Uno de los gluones resultantes de este vértice se propaga y luego se divide en un par quark bottom-antibottom (g→bb̅). El estado final es un gluón y un par bb̅.",
    "filename": "10000014.png"
  },
  {
    "code": "10000015",
    "description": "gg → q (→g) → bb̅",
    "explanation": "Scattering de protón-protón (o protón-antiprotón) a nivel de partones. Dos gluones (gg) interactúan mediante un quark (q) intercambiado en el canal t (o u). El quark intercambiado emite un gluón (q→g) antes de que la interacción se complete, resultando en un par quark bottom-antibottom (bb̅) y un gluón en el estado final. Este es un proceso de producción de bb̅g.",
    "filename": "10000015.png"
  },
  {
    "code": "10100001",
    "description": "qq̅ → g → qq̅",
    "explanation": "Scattering de protón-protón (o protón-antiprotón) a nivel de partones. Aniquilación de un par quark-antiquark (qq̅) en un gluón virtual (g) en el canal s, el cual luego se materializa en otro par quark-antiquark (qq̅). Este representa el scattering qq̅ elástico o con cambio de sabor a través de un gluón intermediario.",
    "filename": "10100001.png"
  },
  {
    "code": "10100002",
    "description": "qq̅ → g → qq̅",
    "explanation": "Scattering de protón-protón (o protón-antiprotón) a nivel de partones. Scattering de un quark y un antiquark (qq̅) que intercambian un gluón (g) en el canal t (o u), resultando en un par quark-antiquark (qq̅) en el estado final. Representa el scattering elástico o con cambio de sabor. (Nota: la imagen asociada muestra qq → qq, pero la descripción textual indica qq̅ → qq̅).",
    "filename": "10100002.png"
  },
  {
    "code": "10100003",
    "description": "qq̅ → g (→g) → qq̅",
    "explanation": "Scattering de protón-protón (o protón-antiprotón) a nivel de partones. Un quark y un antiquark (qq̅) interactúan. En este diagrama, típicamente un gluón es emitido por una de las líneas de quarks iniciales (radiación de estado inicial, ISR) o, más comúnmente como se muestra en la imagen, un gluón intermediario (g) en el canal s se divide en otro gluón (g→g) antes de producir el par quark-antiquark (qq̅). O, como sugiere la descripción, el gluón propagador se ramifica en otro gluón antes de decaer a qq̅. La imagen `10100003.png` muestra un gluón en el estado final que proviene de la ramificación de tres gluones del gluón intermediario.",
    "filename": "10100003.png"
  },
  {
    "code": "10100004",
    "description": "qq̅ → g → q(→g)q̅",
    "explanation": "Scattering de protón-protón (o protón-antiprotón) a nivel de partones. Un par quark-antiquark (qq̅) se aniquila en un gluón intermediario (g) en el canal s. Este gluón luego produce un par quark-antiquark (qq̅), y uno de los quarks finales emite un gluón (q→g) por radiación de estado final (FSR). El estado final es qq̅g.",
    "filename": "10100004.png"
  },
  {
    "code": "10100011",
    "description": "qq̅ → g → bb̅",
    "explanation": "Scattering de protón-protón (o protón-antiprotón) a nivel de partones. Aniquilación de un par quark-antiquark (qq̅) de cualquier sabor ligero en un gluón virtual (g) en el canal s. Este gluón luego se materializa en un par de quarks bottom-antibottom (bb̅). Es un proceso de producción de quarks bottom.",
    "filename": "10100011.png"
  },
  {
    "code": "10100012",
    "description": "bb̅ → g → bb̅",
    "explanation": "Scattering de protón-protón (o protón-antiprotón) a nivel de partones. Un par quark bottom-antibottom (bb̅) interactúa intercambiando un gluón (g) en el canal t (o u), resultando en un par bottom-antibottom (bb̅) en el estado final. Representa el scattering elástico de quarks bottom.",
    "filename": "10100012.png"
  },
  {
    "code": "10100013",
    "description": "bb̅ → g (→g) → bb̅",
    "explanation": "Scattering de protón-protón (o protón-antiprotón) a nivel de partones. Un par quark bottom-antibottom (bb̅) se aniquila en un gluón intermediario (g) en el canal s. Este gluón intermediario se ramifica en otro gluón (vértice de tres gluones) antes de producir de nuevo un par bottom-antibottom (bb̅). El estado final es bb̅g.",
    "filename": "10100013.png"
  },
  {
    "code": "10100014",
    "description": "qq̅ → g → b(→g)b̅",
    "explanation": "Scattering de protón-protón (o protón-antiprotón) a nivel de partones. Un par quark-antiquark (qq̅) de sabor ligero se aniquila en un gluón intermediario (g) en el canal s. Este gluón produce un par quark bottom-antibottom (bb̅), y uno de los quarks bottom finales emite un gluón (b→g) por radiación de estado final (FSR). El estado final es bb̅g.",
    "filename": "10100014.png"
  },
  {
    "code": "10200001",
    "description": "gq̅ → q (g→qq̅)",
    "explanation": "Scattering de protón-protón (o protón-antiprotón) a nivel de partones. Un gluón (g) y un antiquark (q̅) interactúan. El antiquark emite (o absorbe) un quark (q) que se convierte en un quark virtual (propagador). El gluón inicial se acopla a este quark propagador, y el quark propagador luego emite el antiquark final. El gluón incidente (o el emitido por el antiquark) se divide en un par quark-antiquark (g→qq̅). El estado final es qq̅q̅.",
    "filename": "10200001.png"
  },
  {
    "code": "10200002",
    "description": "gq̅ → qqq̅",
    "explanation": "Scattering de protón-protón (o protón-antiprotón) a nivel de partones. Un gluón (g) y un antiquark (q̅) interactúan para producir tres quarks y un antiquark (qqq̅) en el estado final. Este diagrama específico muestra al gluón dividiéndose en un par qq̅, y el antiquark inicial interactúa con uno de estos quarks intercambiando un gluón para producir el quark final q y el antiquark q̅. El otro quark del par original permanece. El estado final es más precisamente q q q̅.",
    "filename": "10200002.png"
  },
  {
    "code": "10200003",
    "description": "gq̅ → q̅ (g→qq̅)",
    "explanation": "Scattering de protón-protón (o protón-antiprotón) a nivel de partones. Un gluón (g) y un antiquark (q̅) interactúan. El gluón se divide en un par quark-antiquark (g→qq̅). El antiquark inicial se propaga y permanece en el estado final. El estado final es qq̅q̅.",
    "filename": "10200003.png"
  },
  {
    "code": "10200004",
    "description": "gq̅ → qq̅q̅",
    "explanation": "Scattering de protón-protón (o protón-antiprotón) a nivel de partones. Un gluón (g) y un antiquark (q̅) interactúan para producir un quark y tres antiquarks (qq̅q̅). Similar al 10200002, pero involucrando más antiquarks. El diagrama muestra al gluón interactuando con el antiquark, produciendo un par quark-antiquark y otro quark, mientras el antiquark inicial emite un gluón que se divide en otro par quark-antiquark. Es un proceso complejo de producción de múltiples partones.",
    "filename": "10200004.png"
  },
  {
    "code": "10200011",
    "description": "gq → q (g→bb̅)",
    "explanation": "Scattering de protón-protón (o protón-antiprotón) a nivel de partones. Un gluón (g) y un quark (q) interactúan. El quark (q) se propaga y permanece en el estado final. El gluón inicial se divide en un par quark bottom-antibottom (g→bb̅). El estado final es qbb̅.",
    "filename": "10200011.png"
  },
  {
    "code": "10200012",
    "description": "gq → qbb̅",
    "explanation": "Scattering de protón-protón (o protón-antiprotón) a nivel de partones. Un gluón (g) y un quark (q) interactúan para producir un quark (q) y un par bottom-antibottom (bb̅). El diagrama muestra al quark inicial emitiendo un gluón, el cual luego se divide en el par bb̅. El quark inicial continúa hacia el estado final. El estado final es qbb̅.",
    "filename": "10200012.png"
  },
  {
    "code": "10200013",
    "description": "gq̅ → q̅ (g→bb̅)",
    "explanation": "Scattering de protón-protón (o protón-antiprotón) a nivel de partones. Un gluón (g) y un antiquark (q̅) interactúan. El antiquark (q̅) se propaga y permanece en el estado final. El gluón inicial se divide en un par quark bottom-antibottom (g→bb̅). El estado final es q̅bb̅.",
    "filename": "10200013.png"
  },
  {
    "code": "10200014",
    "description": "gq̅ → q̅bb̅",
    "explanation": "Scattering de protón-protón (o protón-antiprotón) a nivel de partones. Un gluón (g) y un antiquark (q̅) interactúan para producir un antiquark (q̅) y un par bottom-antibottom (bb̅). El diagrama muestra al antiquark inicial emitiendo un gluón, el cual luego se divide en el par bb̅. El antiquark inicial continúa hacia el estado final. El estado final es q̅bb̅.",
    "filename": "10200014.png"
  },
  {
    "code": "11101001",
    "description": "pp(gg)→g→bb̅",
    "explanation": "Scattering de protón-protón a nivel de protón. Los gluones (gg) dentro de los protones que colisionan (pp) se aniquilan en un gluón intermediario (g) en el canal s. Este gluón luego se desintegra en un par de quarks bottom-antibottom (bb̅). Los círculos rayados representan los protones y su contenido de partones. La etiqueta 'x << 1' y 'x ~ O(1)' indica las fracciones de momento de los gluones incidentes, una siendo mucho menor que 1 y la otra de orden 1.",
    "filename": "11101001.png"
  },
  {
    "code": "19001001",
    "description": "cg → c → cZ",
    "explanation": "Scattering de protón-protón (o protón-antiprotón) a nivel de partones, categorizado como 'otro'. Un quark charm (c) y un gluón (g) interactúan. El quark charm absorbe (o emite) el gluón, se propaga como un quark charm intermediario (c) en el canal s, y luego emite un bosón Z (Z) y un quark charm (c) final. Es la producción de un bosón Z asociado con un quark charm.",
    "filename": "19001001.png"
  },
  {
    "code": "19001002",
    "description": "qq̅ → cc̅ Z with gluon splitting",
    "explanation": "Scattering de protón-protón (o protón-antiprotón) a nivel de partones, categorizado como 'otro'. Un par quark-antiquark (qq̅) de sabor ligero interactúa, produciendo un bosón Z (Z) y un par de quarks charm-anticharm (cc̅). El par cc̅ se origina de la división de un gluón (g→cc̅), donde el gluón es emitido por una de las líneas de quarks iniciales o intermedias.",
    "filename": "19001002.png"
  },
  {
    "code": "19001003",
    "description": "qq̅ → cc̅ Z with Z radiation",
    "explanation": "Scattering de protón-protón (o protón-antiprotón) a nivel de partones, categorizado como 'otro'. Un par quark-antiquark (qq̅) de sabor ligero se aniquila, produciendo un par charm-anticharm (cc̅) a través de un gluón intermediario. Uno de los quarks charm (o el gluón intermediario) emite un bosón Z (Z) (radiación de estado final o del propagador). El estado final es cc̅Z.",
    "filename": "19001003.png"
  },
  {
    "code": "19001004",
    "description": "gg → cc̅ Z with Z radiation",
    "explanation": "Scattering de protón-protón (o protón-antiprotón) a nivel de partones, categorizado como 'otro'. Dos gluones (gg) se aniquilan, produciendo un par quark charm-anticharm (cc̅) a través de un gluón intermediario en el canal s. Uno de los quarks charm (o el gluón intermediario) emite un bosón Z (Z). El estado final es cc̅Z.",
    "filename": "19001004.png"
  },
  {
    "code": "20000001",
    "description": "ep scatter via γ on quark",
    "explanation": "Scattering electrón-protón (ep) a nivel de partones. Un electrón (e) interactúa con un quark (q) dentro del protón mediante el intercambio de un fotón virtual (γ). Esto es un ejemplo de Dispersión Inelástica Profunda (DIS) donde el electrón dispersa elásticamente de un quark.",
    "filename": "20000001.png"
  },
  {
    "code": "20000002",
    "description": "ep scatter via γ on gluon",
    "explanation": "Scattering electrón-protón (ep) a nivel de partones. Un electrón (e) interactúa con el protón. El electrón emite un fotón virtual (γ), el cual luego interactúa con un gluón (g) dentro del protón. Este proceso se conoce como fusión fotón-gluón, donde el fotón y el gluón se fusionan para producir un par quark-antiquark (no mostrado explícitamente como estado final, pero implícito en la interacción con el gluón).",
    "filename": "20000002.png"
  },
  {
    "code": "21000001",
    "description": "ep scatter via γ on proton",
    "explanation": "Scattering electrón-protón (ep) a nivel de protón. Un electrón (e) interactúa con un protón (p) mediante el intercambio de un fotón virtual (γ). El círculo rayado representa el protón como una entidad compuesta, y las líneas salientes indican los productos de la fragmentación del protón después de la interacción.",
    "filename": "21000001.png"
  },
  {
    "code": "30000001",
    "description": "ll → γ → ff",
    "explanation": "Scattering leptón-leptón (ll). Dos leptones iniciales (por ejemplo, e⁺e⁻) se aniquilan en un fotón virtual (γ) en el canal s. Este fotón luego se materializa en un par fermión-antifermión (ff), que pueden ser otros leptones o quarks.",
    "filename": "30000001.png"
  },
  {
    "code": "30200001",
    "description": "ll → γ → qq g",
    "explanation": "Scattering leptón-leptón (ll). Dos leptones iniciales se aniquilan en un fotón virtual (γ) en el canal s. El fotón luego produce un par quark-antiquark (qq̅), y uno de los quarks (o el antiquark, o el fotón intermediario) emite un gluón (g) por radiación de estado final (FSR). El estado final es qq̅g.",
    "filename": "30200001.png"
  },
  {
    "code": "31000001",
    "description": "ee → γ → ee (t-channel)",
    "explanation": "Scattering leptón-leptón. Dos electrones (ee) interactúan mediante el intercambio de un fotón virtual (γ) en el canal t. Este es el scattering de Møller. Las flechas indican que ambos son electrones (e⁻e⁻ → e⁻e⁻).",
    "filename": "31000001.png"
  },
  {
    "code": "31000002",
    "description": "e-e+ → γ → e-e+ (t-channel)",
    "explanation": "Scattering leptón-leptón. Un electrón (e⁻) y un positrón (e⁺) interactúan mediante el intercambio de un fotón virtual (γ) en el canal t. Este es el scattering de Bhabha en el canal t. (Nota: el canal s también contribuye al scattering de Bhabha, pero este diagrama es específicamente del canal t).",
    "filename": "31000002.png"
  },
  {
    "code": "31001001",
    "description": "e+e-→γ*/Z0→bb̅",
    "explanation": "Scattering leptón-leptón. Aniquilación de un par electrón-positrón (e⁺e⁻) en un fotón virtual (γ*) o un bosón Z neutro (Z⁰) en el canal s. Esta partícula intermediaria luego se desintegra en un par de quarks bottom-antibottom (bb̅). Los puntos indican los vértices de la interacción.",
    "filename": "31001001.png"
  },
  {
    "code": "32000001",
    "description": "ee → Z0 → ff",
    "explanation": "Scattering leptón-leptón. Un par electrón-positrón (ee, implícitamente e⁺e⁻ dado el propagador Z⁰) se aniquila en un bosón Z neutro (Z⁰) en el canal s. El bosón Z⁰ luego se desintegra en un par fermión-antifermión (ff), que pueden ser leptones o quarks.",
    "filename": "32000001.png"
  },
  {
    "code": "40000001",
    "description": "pp(gg)→g→Z0+jet",
    "explanation": "Física electrodébil. En colisiones protón-protón (pp), dos gluones (gg) de los protones incidentes interactúan. Uno de los gluones se divide en un par quark-antiquark (no explícito, pero inferido por el propagador quark). Este quark (o antiquark) interactúa con el otro gluón inicial para producir un quark que luego emite un bosón Z⁰ y un jet (quark o gluón). El diagrama muestra de forma más simple que un quark de un protón interactúa con un gluón del otro, produciendo un quark y un bosón Z⁰. El quark saliente se manifiesta como un jet.",
    "filename": "40000001.png"
  },
  {
    "code": "40000002",
    "description": "pp(gg)→g→Z0+c-jet",
    "explanation": "Física electrodébil. Similar al 40000001, pero el jet producido asociado con el bosón Z⁰ es específicamente un jet de quark charm (c-jet). Esto implica que el quark que emite el Z⁰, o el quark que resulta de la interacción gluón-partón, es un quark charm.",
    "filename": "40000002.png"
  },
  {
    "code": "40000003",
    "description": "pp→qq̅→Z0 with intrinsic charm in",
    "explanation": "Física electrodébil. Producción de un bosón Z⁰ en colisiones protón-protón (pp). Un par quark-antiquark (qq̅) de los protones se aniquila para formar el Z⁰. Este diagrama ilustra un escenario donde un quark charm (c) intrínseco de uno de los protones participa en la aniquilación para producir el Z⁰, y el otro quark (q) del protón también participa.",
    "filename": "40000003.png"
  },
  {
    "code": "40000004",
    "description": "pp→qq̅→Z0 with cc̅ from gluon radiation",
    "explanation": "Física electrodébil. Producción de un bosón Z⁰ en colisiones protón-protón (pp) a partir de la aniquilación de un par quark-antiquark (qq̅). Además, un par de quarks charm-anticharm (cc̅) es producido a partir de la radiación de un gluón, que a su vez es emitido por una de las líneas de quarks iniciales o por el bosón Z⁰. El diagrama muestra un gluón emitido por el quark q̅ que se divide en cc̅.",
    "filename": "40000004.png"
  },
  {
    "code": "40000005",
    "description": "pp→qq̅→Z0 with cc̅ in double parton scatter",
    "explanation": "Física electrodébil. Producción de un bosón Z⁰ en colisiones protón-protón (pp) a partir de la aniquilación de un par quark-antiquark (qq̅). Simultáneamente, en una interacción de partones doble (double parton scattering, DPS), otro par de partones (aquí gluones) de los mismos protones producen un par charm-anticharm (cc̅). Los puntos indican los vértices de la producción de Z⁰ y cc̅.",
    "filename": "40000005.png"
  },
  {
    "code": "40000006",
    "description": "pp→qq̅→Z0→μ+ μ-",
    "explanation": "Física electrodébil. Proceso Drell-Yan en colisiones protón-protón (pp). Un par quark-antiquark (qq̅) de los protones se aniquila para formar un bosón Z⁰ virtual. El bosón Z⁰ luego se desintegra en un par de muones, un muon positivo (μ⁺) y un muon negativo (μ⁻).",
    "filename": "40000006.png"
  },
  {
    "code": "40000007",
    "description": "pp→gg→cc̅ with Z0radiation",
    "explanation": "Física electrodébil. En colisiones protón-protón (pp), dos gluones (gg) de los protones incidentes se fusionan para producir un par quark charm-anticharm (cc̅). Una de las líneas de quarks charm (o el propagador intermediario) emite un bosón Z⁰. El estado final es cc̅Z⁰.",
    "filename": "40000007.png"
  },
  {
    "code": "40000010",
    "description": "pp→qq̅→Z0→μ+ μ-",
    "explanation": "Física electrodébil. Proceso Drell-Yan en colisiones protón-protón (pp). Un par quark-antiquark (qq̅) de los protones se aniquila para formar un bosón Z⁰ virtual (o fotón virtual). El Z⁰ luego se desintegra en un par de muones (μ⁺μ⁻). Esencialmente el mismo proceso que 40000006.",
    "filename": "40000010.png"
  },
  {
    "code": "40000011",
    "description": "pp→qg→Z0→μ+ μ- + quark jet",
    "explanation": "Física electrodébil. En colisiones protón-protón (pp), un quark (q) de un protón interactúa con un gluón (g) del otro protón. Esta interacción produce un bosón Z⁰ y un quark (q') que se manifiesta como un jet. El bosón Z⁰ subsecuentemente se desintegra en un par de muones (μ⁺μ⁻). El estado final es μ⁺μ⁻ + jet.",
    "filename": "40000011.png"
  },
  {
    "code": "40000012",
    "description": "pp→qq̅→Z0→μ+ μ- + gluon jet",
    "explanation": "Física electrodébil. En colisiones protón-protón (pp), un par quark-antiquark (qq̅) de los protones se aniquila para formar un bosón Z⁰. Una de las líneas de quarks iniciales (o el Z⁰) emite un gluón (g), que se manifiesta como un jet. El bosón Z⁰ luego se desintegra en un par de muones (μ⁺μ⁻). El estado final es μ⁺μ⁻ + jet de gluón.",
    "filename": "40000012.png"
  },
  {
    "code": "40000101",
    "description": "Z + γ (t-channel)",
    "explanation": "Física electrodébil. Aniquilación de un par quark-antiquark (q q̅) que produce un bosón Z y un fotón (γ). En este diagrama (canal t), un quark inicial emite el bosón Z, se propaga como un quark virtual, y luego emite el fotón (o viceversa). Los quarks finales son un par leptón-antileptón (l⁻l⁺) provenientes de la desintegración del Z.",
    "filename": "40000101.png"
  },
  {
    "code": "40000102",
    "description": "Z + γ (u-channel)",
    "explanation": "Física electrodébil. Aniquilación de un par quark-antiquark (q q̅) que produce un bosón Z y un fotón (γ). Similar al canal t (40000101), pero con las emisiones del Z y γ intercambiadas entre el quark y el antiquark, o con el propagador cruzado (canal u). El Z se desintegra en un par l⁻l⁺.",
    "filename": "40000102.png"
  },
  {
    "code": "40000104",
    "description": "Z + γ from FSR",
    "explanation": "Física electrodébil. Aniquilación de un par quark-antiquark (q q̅) para producir un bosón Z intermediario. El bosón Z luego se desintegra en un par leptón-antileptón (l⁺l⁻). Uno de los leptones finales emite un fotón (γ) por radiación de estado final (FSR).",
    "filename": "40000104.png"
  },
  {
    "code": "40000111",
    "description": "W+ + γ (t-channel)",
    "explanation": "Física electrodébil. Producción asociada de un bosón W⁺ y un fotón (γ) a partir de la aniquilación de un quark (q) y un antiquark de diferente sabor (q̅'). En este diagrama (canal t), el quark q inicial emite el bosón W⁺, se propaga como un quark virtual, y luego emite el fotón (o viceversa). El W⁺ se desintegra en un leptón cargado positivamente (l⁺) y un neutrino (νl).",
    "filename": "40000111.png"
  },
  {
    "code": "40000112",
    "description": "W+ + γ (u-channel)",
    "explanation": "Física electrodébil. Producción asociada de un bosón W⁺ y un fotón (γ) a partir de la aniquilación de un quark (q) y un antiquark de diferente sabor (q̅'). Similar al canal t (40000111), pero corresponde al canal u, donde el antiquark q̅' emite el W⁺ y el quark q emite el fotón (o con el propagador cruzado). El W⁺ se desintegra en un leptón cargado positivamente (l⁺) y un neutrino (νl).",
    "filename": "40000112.png"
  },
  {
    "code": "40000113",
    "description": "W+ + γ (s-channel)",
    "explanation": "Física electrodébil. Producción asociada de un bosón W⁺ y un fotón (γ). Este diagrama muestra una interacción más compleja donde el fotón es irradiado desde el propagador W intermediario, o desde un vértice que involucra tres bosones de gauge (WWγ). Los quarks iniciales (q, q̅') se aniquilan. El W⁺ se desintegra en l⁺νl.",
    "filename": "40000113.png"
  },
  {
    "code": "40000114",
    "description": "W+ + γ from FSR",
    "explanation": "Física electrodébil. Aniquilación de un par quark-antiquark (q q̅') para producir un bosón W⁺ intermediario. El bosón W⁺ luego se desintegra en un leptón cargado positivamente (l⁺) y un neutrino (νl). El leptón cargado l⁺ emite un fotón (γ) por radiación de estado final (FSR).",
    "filename": "40000114.png"
  },
  {
    "code": "40000121",
    "description": "W- + γ (t-channel)",
    "explanation": "Física electrodébil. Producción asociada de un bosón W⁻ y un fotón (γ) a partir de la aniquilación de un quark (q) y un antiquark de diferente sabor (q̅'). En este diagrama (canal t), el quark q inicial emite el bosón W⁻, se propaga como un quark virtual, y luego emite el fotón (o viceversa). El W⁻ se desintegra en un leptón cargado negativamente (l⁻) y un antineutrino (ν̅l).",
    "filename": "40000121.png"
  },
  {
    "code": "40000122",
    "description": "W- + γ (u-channel)",
    "explanation": "Física electrodébil. Producción asociada de un bosón W⁻ y un fotón (γ) a partir de la aniquilación de un quark (q) y un antiquark de diferente sabor (q̅'). Similar al canal t (40000121), pero corresponde al canal u. El W⁻ se desintegra en un leptón cargado negativamente (l⁻) y un antineutrino (ν̅l).",
    "filename": "40000122.png"
  },
  {
    "code": "40000123",
    "description": "W- + γ (s-channel)",
    "explanation": "Física electrodébil. Producción asociada de un bosón W⁻ y un fotón (γ). Similar al 40000113, pero para W⁻. El fotón es irradiado desde el propagador W intermediario o un vértice WWγ. Los quarks iniciales (q, q̅') se aniquilan. El W⁻ se desintegra en l⁻ν̅l.",
    "filename": "40000123.png"
  },
  {
    "code": "40000124",
    "description": "W- + γ from FSR",
    "explanation": "Física electrodébil. Aniquilación de un par quark-antiquark (q q̅') para producir un bosón W⁻ intermediario. El bosón W⁻ luego se desintegra en un leptón cargado negativamente (l⁻) y un antineutrino (ν̅l). El leptón cargado l⁻ emite un fotón (γ) por radiación de estado final (FSR).",
    "filename": "40000124.png"
  },
  {
    "code": "40000141",
    "description": "W/Z + γ (t-channel)",
    "explanation": "Física electrodébil. Diagrama genérico para la producción de un bosón W o Z junto con un fotón (γ) a través del canal t. Los quarks iniciales son q y q̅⁽'⁾. El bosón W/Z se desintegra en un par leptón-antileptón (o leptón-neutrino). La etiqueta Z(W) indica que el bosón masivo puede ser un Z o un W. l⁻(νl) indica que el segundo leptón es l⁻ si el bosón es Z, o un neutrino si es un W.",
    "filename": "40000141.png"
  },
  {
    "code": "40000142",
    "description": "W/Z + γ (u-channel)",
    "explanation": "Física electrodébil. Diagrama genérico para la producción de un bosón W o Z junto con un fotón (γ) a través del canal u. Similar al 40000141.",
    "filename": "40000142.png"
  },
  {
    "code": "40000144",
    "description": "W/Z + γ from FSR",
    "explanation": "Física electrodébil. Diagrama genérico para la producción de un bosón W o Z donde el fotón (γ) es emitido por radiación de estado final (FSR) de uno de los leptones de la desintegración del W/Z. Los quarks iniciales son q y q̅⁽'⁾.",
    "filename": "40000144.png"
  },
  {
    "code": "40000201",
    "description": "qq̅ → Z/γ → W+W-",
    "explanation": "Física electrodébil. Aniquilación de un par quark-antiquark (qq̅) en un bosón Z o un fotón virtual (Z⁰/γ*) en el canal s. Esta partícula intermediaria luego se desintegra en un par de bosones W⁺W⁻.",
    "filename": "40000201.png"
  },
  {
    "code": "40000202",
    "description": "qq̅ → W+W- t-channel",
    "explanation": "Física electrodébil. Producción de un par de bosones W⁺W⁻ a partir de la aniquilación de un par quark-antiquark (qq̅) a través del intercambio de un quark (q') en el canal t. Esto implica un vértice de acoplamiento cuádruple de bosones o dos vértices de tres bosones.",
    "filename": "40000202.png"
  },
  {
    "code": "40001001",
    "description": "pp(gg)→g→Z0+jet (with beam energy)",
    "explanation": "Física electrodébil. Colisión protón-protón (pp) a 3.5 TeV por haz. Un quark de un protón interactúa con un gluón del otro protón para producir un bosón Z⁰ y un quark saliente que forma un jet. Esencialmente el mismo proceso que 40000001 pero especificando la energía del haz.",
    "filename": "40001001.png"
  },
  {
    "code": "40001002",
    "description": "pp(gg)→g→Z0+c-jet (with beam energy)",
    "explanation": "Física electrodébil. Colisión protón-protón (pp) a 3.5 TeV por haz. Similar al 40001001, pero el jet producido asociado con el bosón Z⁰ es específicamente un jet de quark charm (c-jet). Esencialmente el mismo proceso que 40000002 pero especificando la energía del haz.",
    "filename": "40001002.png"
  },
  {
    "code": "41000001",
    "description": "pp→gs→W-c",
    "explanation": "Física electrodébil. En colisiones protón-protón (pp), un gluón (g) de un protón interactúa con un quark strange (s) del otro protón. Esta interacción produce un bosón W⁻ y un quark charm (c). El quark s se transforma en un quark c mediante la emisión del W⁻.",
    "filename": "41000001.png"
  },
  {
    "code": "41000002",
    "description": "pp→ud̅→W+→μ+ νμ",
    "explanation": "Física electrodébil. Proceso Drell-Yan en colisiones protón-protón (pp). Un quark up (u) de un protón y un antiquark down (d̅) de otro protón (o del mar de partones del mismo protón) se aniquilan para formar un bosón W⁺. El bosón W⁺ luego se desintegra en un muon positivo (μ⁺) y un neutrino muónico (νμ).",
    "filename": "41000002.png"
  },
  {
    "code": "41000003",
    "description": "pp→ud̅→W+ with intrinsic charm in",
    "explanation": "Física electrodébil. Producción de un bosón W⁺ en colisiones protón-protón (pp) a partir de la aniquilación de un quark up (u) y un antiquark down (d̅). Este diagrama ilustra un escenario donde un quark charm (c) intrínseco de uno de los protones también está involucrado en la interacción, posiblemente como un espectador o contribuyendo a través de bucles no mostrados explícitamente.",
    "filename": "41000003.png"
  },
  {
    "code": "41000004",
    "description": "pp→ud̅→W+ with cc̅ from gluon radiation",
    "explanation": "Física electrodébil. Producción de un bosón W⁺ en colisiones protón-protón (pp) a partir de la aniquilación de un quark up (u) y un antiquark down (d̅). Además, un par de quarks charm-anticharm (cc̅) es producido a partir de la radiación de un gluón, que es emitido por una de las líneas de quarks iniciales (u o d̅) o por el W⁺.",
    "filename": "41000004.png"
  },
  {
    "code": "41000005",
    "description": "pp→ud̅→W+ with cc̅ in double parton scatter",
    "explanation": "Física electrodébil. Producción de un bosón W⁺ en colisiones protón-protón (pp) a partir de la aniquilación de un quark up (u) y un antiquark down (d̅). Simultáneamente, en una interacción de partones doble (DPS), otro par de partones (aquí gluones) de los mismos protones producen un par charm-anticharm (cc̅).",
    "filename": "41000005.png"
  },
  {
    "code": "41001001",
    "description": "pp→gs→W-c (with beam energy)",
    "explanation": "Física electrodébil. Colisión protón-protón (pp) a 3.5 TeV por haz. Un gluón (g) de un protón interactúa con un quark strange (s) del otro protón para producir un bosón W⁻ y un quark charm (c). Esencialmente el mismo proceso que 41000001 pero especificando la energía del haz.",
    "filename": "41001001.png"
  },
  {
    "code": "41001002",
    "description": "pp→ud̅→W+→μ+ νμ (with beam energy)",
    "explanation": "Física electrodébil. Colisión protón-protón (pp) a 3.5 TeV por haz. Un quark up (u) y un antiquark down (d̅) se aniquilan para formar un bosón W⁺, que luego se desintegra en un muon positivo (μ⁺) y un neutrino muónico (νμ). Esencialmente el mismo proceso que 41000002 pero especificando la energía del haz.",
    "filename": "41001002.png"
  },
  {
    "code": "42000001",
    "description": "Gluon fusion Higgs production via top",
    "explanation": "Física electrodébil, producción de Higgs. Dos gluones (gg) de los protones incidentes se fusionan para producir un bosón de Higgs (H⁰). Esta fusión ocurre a través de un bucle (loop) de quarks top (t, t̅), ya que el Higgs no se acopla directamente a los gluones a nivel de árbol.",
    "filename": "42000001.png"
  },
  {
    "code": "42000002",
    "description": "Gluon fusion Higgs production",
    "explanation": "Física electrodébil, producción de Higgs. Representación simplificada de la fusión de gluones (gg) para producir un bosón de Higgs (H⁰). El bucle de quarks pesados (principalmente top) está implícito en el acoplamiento efectivo ggH.",
    "filename": "42000002.png"
  },
  {
    "code": "42100001",
    "description": "Higgs strahlung from W-",
    "explanation": "Física electrodébil, producción de Higgs. Proceso de 'Higgs-strahlung' o producción asociada de Higgs. Un par quark-antiquark (q q̅') se aniquila para producir un bosón W⁻ virtual, el cual luego emite un bosón de Higgs (H⁰) y se convierte en un W⁻ real (o viceversa, el W⁻ real emite un H⁰ virtual). El W⁻ final no se muestra desintegrándose.",
    "filename": "42100001.png"
  },
  {
    "code": "42100002",
    "description": "Higgs strahlung from W+",
    "explanation": "Física electrodébil, producción de Higgs. Proceso de 'Higgs-strahlung'. Un par quark-antiquark (q q̅') se aniquila para producir un bosón W⁺ virtual, el cual luego emite un bosón de Higgs (H⁰) y se convierte en un W⁺ real. El W⁺ final no se muestra desintegrándose.",
    "filename": "42100002.png"
  },
  {
    "code": "42100003",
    "description": "Higgs strahlung from W",
    "explanation": "Física electrodébil, producción de Higgs. Diagrama genérico de 'Higgs-strahlung' donde un par quark-antiquark (q q̅') produce un bosón W (W⁺ o W⁻) asociado con un bosón de Higgs (H⁰).",
    "filename": "42100003.png"
  },
  {
    "code": "42100004",
    "description": "Higgs strahlung from Z0",
    "explanation": "Física electrodébil, producción de Higgs. Proceso de 'Higgs-strahlung'. Un par quark-antiquark (qq̅) o electrón-positrón se aniquila para producir un bosón Z⁰ virtual, el cual luego emite un bosón de Higgs (H⁰) y se convierte en un Z⁰ real. El Z⁰ final no se muestra desintegrándose.",
    "filename": "42100004.png"
  },
  {
    "code": "42300001",
    "description": "Associated Higgs production",
    "explanation": "Física electrodébil, producción de Higgs. Dos gluones (gg) interactúan para producir un par quark-antiquark (qq̅). El bosón de Higgs (H⁰) es emitido por una de las líneas de quarks (q o q̅). Este es un modo de producción asociada de Higgs con quarks ligeros.",
    "filename": "42300001.png"
  },
  {
    "code": "42300002",
    "description": "Associated Higgs production with top",
    "explanation": "Física electrodébil, producción de Higgs. Dos gluones (gg) se fusionan para producir un par de quarks top-antitop (tt̅). El bosón de Higgs (H⁰) es emitido por una de las líneas de quarks top (t o t̅). Este es el proceso de producción tt̅H.",
    "filename": "42300002.png"
  },
  {
    "code": "42600001",
    "description": "H → WW",
    "explanation": "Física electrodébil, desintegración de Higgs. Un bosón de Higgs (H⁰) se desintegra en un par de bosones W (W⁺W⁻). Al menos uno de los W debe ser virtual si la masa del Higgs es menor que 2*M_W.",
    "filename": "42600001.png"
  },
  {
    "code": "42600002",
    "description": "H → ZZ",
    "explanation": "Física electrodébil, desintegración de Higgs. Un bosón de Higgs (H⁰) se desintegra en un par de bosones Z (Z⁰Z⁰). Al menos uno de los Z debe ser virtual si la masa del Higgs es menor que 2*M_Z.",
    "filename": "42600002.png"
  },
  {
    "code": "42700001",
    "description": "H → γ γ (via top)",
    "explanation": "Física electrodébil, desintegración de Higgs. Un bosón de Higgs (H⁰) se desintegra en dos fotones (γγ). Esta desintegración ocurre a través de bucles de partículas cargadas que se acoplan al Higgs. Este diagrama muestra específicamente el bucle dominante de quarks top (t).",
    "filename": "42700001.png"
  },
  {
    "code": "42700002",
    "description": "H → γ γ",
    "explanation": "Física electrodébil, desintegración de Higgs. Representación simplificada de la desintegración del bosón de Higgs (H⁰) en dos fotones (γγ). El bucle de partículas cargadas (principalmente quarks top y bosones W) está implícito.",
    "filename": "42700002.png"
  },
  {
    "code": "42800001",
    "description": "H top loop correction",
    "explanation": "Física electrodébil, correcciones de Higgs. Corrección de bucle (loop) al propagador del bosón de Higgs (H⁰) debido a un bucle de quarks top (t, t̅). Esto contribuye a la autoenergía del Higgs.",
    "filename": "42800001.png"
  },
  {
    "code": "42800002",
    "description": "H stop loop correction",
    "explanation": "Física electrodébil, correcciones de Higgs (posiblemente BSM/SUSY). Corrección de bucle al propagador del bosón de Higgs (H⁰) debido a un bucle de squarks top (stop, t̃). Esto es relevante en modelos supersimétricos.",
    "filename": "42800002.png"
  },
  {
    "code": "42800003",
    "description": "H stop loop correction",
    "explanation": "Física electrodébil, correcciones de Higgs (posiblemente BSM/SUSY). Similar a 42800002, una corrección de bucle al propagador del Higgs (H⁰) debido a un bucle de squarks top (t̃, t̃̅).",
    "filename": "42800003.png"
  },
  {
    "code": "43000001",
    "description": "Drell Yan process with generic leptons",
    "explanation": "Física electrodébil, proceso Drell-Yan. En colisiones protón-protón (pp), un par quark-antiquark de los protones se aniquila, produciendo un fotón virtual (γ*) o un bosón Z⁰ (Z⁰) intermediario. Esta partícula luego se desintegra en un par de leptones cargados genéricos (l⁺l⁻).",
    "filename": "43000001.png"
  },
  {
    "code": "43000002",
    "description": "Drell Yan process with electrons",
    "explanation": "Física electrodébil, proceso Drell-Yan. Similar a 43000001, pero el par de leptones finales es específicamente un electrón y un positrón (e⁺e⁻).",
    "filename": "43000002.png"
  },
  {
    "code": "43000003",
    "description": "Drell Yan process with muons",
    "explanation": "Física electrodébil, proceso Drell-Yan. Similar a 43000001, pero el par de leptones finales es específicamente un par de muones (μ⁺μ⁻).",
    "filename": "43000003.png"
  },
  {
    "code": "43000004",
    "description": "Drell Yan process with taus",
    "explanation": "Física electrodébil, proceso Drell-Yan. Similar a 43000001, pero el par de leptones finales es específicamente un par de taus (τ⁺τ⁻).",
    "filename": "43000004.png"
  },
  {
    "code": "43001003",
    "description": "Drell Yan process with muons (with beam energy)",
    "explanation": "Física electrodébil, proceso Drell-Yan. En colisiones protón-protón (pp) a 3.5 TeV por haz, un par quark-antiquark se aniquila produciendo un fotón virtual (γ*) o un bosón Z⁰, que luego se desintegra en un par de muones (μ⁺μ⁻). Esencialmente el mismo proceso que 43000003 pero especificando la energía del haz.",
    "filename": "43001003.png"
  },
  {
    "code": "50100101",
    "description": "Box diagram for K0 mixing with intermediate quarks",
    "explanation": "Física de sabores, quarks ligeros. Diagrama de caja (box) que contribuye a la mezcla K⁰-K̅⁰ (oscilación entre kaón neutro y su antipartícula). Involucra el intercambio de dos bosones W (W⁺W⁻) y quarks up (u, c, t) en el bucle. Los quarks externos son d y s̅ (para K⁰) que se transforman en s y d̅ (para K̅⁰).",
    "filename": "50100101.png"
  },
  {
    "code": "50100102",
    "description": "Box diagram for K0 mixing with intermediate W bosons",
    "explanation": "Física de sabores, quarks ligeros. Otra representación del diagrama de caja para la mezcla K⁰-K̅⁰. Aquí se enfatiza el intercambio de bosones W (W⁺, W⁻) como propagadores externos del bucle, con quarks (u, c, t) y antiquarks (u̅, c̅, t̅) formando los lados internos del bucle. Los quarks externos son d y s̅ que se transforman en s y d̅.",
    "filename": "50100102.png"
  },
  {
    "code": "50201000",
    "description": "non-CP violating leading order EDM diagram for quark",
    "explanation": "Física de sabores, quarks ligeros, diagrama de pingüino. Contribución de orden principal no violadora de CP al momento dipolar eléctrico (EDM) de un quark (qα). Un quark emite un fotón (γ) a través de un bucle que involucra un bosón W (W⁺ o W⁻) y otro quark (qβ). Las interacciones débiles en los vértices están mediadas por elementos de la matriz CKM (Vαβ, V†αβ).",
    "filename": "50201000.png"
  },
  {
    "code": "50201001",
    "description": "CP violating next-to-leading order EDM diagram for quark",
    "explanation": "Física de sabores, quarks ligeros, diagrama de pingüino. Contribución de siguiente orden principal (NLO) violadora de CP al EDM de un quark (qα). Involucra un bucle más complejo con dos bosones W (W⁺, W⁻) intercambiados y múltiples propagadores de quarks (qβ, qγ, qδ) antes de la emisión del fotón (γ).",
    "filename": "50201001.png"
  },
  {
    "code": "50201002",
    "description": "non-CP violating next-to-leading order EDM diagram for quark (incl Z)",
    "explanation": "Física de sabores, quarks ligeros, diagrama de pingüino. Contribución NLO no violadora de CP al EDM de un quark (qα). Este diagrama incluye un bucle con un bosón Z⁰ y un bosón W (W⁺ o W⁻) intercambiados, junto con propagadores de quarks (qα, qβ), antes de la emisión del fotón (γ).",
    "filename": "50201002.png"
  },
  {
    "code": "50201003",
    "description": "CP non-violating next-to-leading order EDM diagram for quark",
    "explanation": "Física de sabores, quarks ligeros, diagrama de pingüino. Contribución NLO no violadora de CP al EDM de un quark (qα). Involucra un bucle con dos bosones W (W⁺, W⁻) como propagadores externos y quarks (qβ, qγ) formando el bucle interno antes de la emisión del fotón (γ).",
    "filename": "50201003.png"
  },
  {
    "code": "50201004",
    "description": "CP non-violating next-to-leading order EDM diagram for quark",
    "explanation": "Física de sabores, quarks ligeros, diagrama de pingüino. Contribución NLO no violadora de CP al EDM de un quark (qα). Diagrama de 'auto-energía' o 'piruleta' donde un quark (qβ) forma un bucle interno con un bosón W (W⁺ o W⁻) conectado a la línea del quark externo (qα), y luego se emite un fotón (γ).",
    "filename": "50201004.png"
  },
  {
    "code": "51000001",
    "description": "D+ → φ π- tree diagram",
    "explanation": "Física de sabores, quarks charm. Diagrama de árbol para la desintegración del mesón D⁺ (constituido por cd̅) en un mesón φ (ss̅) y un mesón π⁺ (ud̅). El quark c se desintegra en un quark s emitiendo un bosón W⁺ virtual, el cual luego se materializa en un par ud̅. El quark d̅ inicial es un espectador. (Nota: la descripción dice π⁻ pero el diagrama es consistente con D⁺ → φ π⁺). Asumiré que el estado final es φ y π⁺ como en la imagen.",
    "filename": "51000001.png"
  },
  {
    "code": "51100001",
    "description": "D- → π- μ+ μ- in SM via Box",
    "explanation": "Física de sabores, quarks charm. Desintegración del mesón D⁻ (c̅d) en un π⁻ (u̅d) y un par μ⁺μ⁻ a través de un diagrama de caja en el Modelo Estándar. Involucra el intercambio de dos bosones W y quarks (d, s, b) en el bucle, con el par μ⁺μ⁻ emergiendo de un neutrino (νμ) que también está en el bucle y se acopla a un W.",
    "filename": "51100001.png"
  },
  {
    "code": "51100101",
    "description": "Box diagram for D0 mixing with intermediate quarks",
    "explanation": "Física de sabores, quarks charm. Diagrama de caja que contribuye a la mezcla D⁰-D̅⁰. Involucra el intercambio de dos bosones W (W⁺W⁻) y quarks down (d, s, b) en el bucle. Los quarks externos son c y u̅ (para D⁰) que se transforman en u y c̅ (para D̅⁰).",
    "filename": "51100101.png"
  },
  {
    "code": "51100102",
    "description": "Box diagram for D0 mixing with intermediate W bosons",
    "explanation": "Física de sabores, quarks charm. Otra representación del diagrama de caja para la mezcla D⁰-D̅⁰, similar a 50100102 pero para mesones D. Los bosones W (W⁻, W⁺) son los propagadores externos del bucle, y los quarks (d,s,b) y antiquarks (d̅,s̅,b̅) forman los lados internos. Los quarks externos son c y u̅ que se transforman en u y c̅.",
    "filename": "51100102.png"
  },
  {
    "code": "51200001",
    "description": "D+ → φ π- penguin diagram",
    "explanation": "Física de sabores, quarks charm. Diagrama de pingüino para la desintegración del mesón D⁺ (cd̅) en un mesón φ (ss̅) y un mesón π⁺ (ud̅). El quark c se transforma en un quark u emitiendo un W⁺ que forma un bucle con quarks (d,s,b). Un gluón o fotón (γ) emitido desde el bucle se materializa en el par ss̅. El d̅ es espectador. (Nota: la descripción dice π⁻, pero el diagrama es consistente con π⁺).",
    "filename": "51200001.png"
  },
  {
    "code": "52000001",
    "description": "Tree diagram B0→K+π- in SM",
    "explanation": "Física de sabores, quarks bottom. Diagrama de árbol para la desintegración del mesón B⁰ (bd̅) en un K⁺ (us̅) y un π⁻ (d̅u). El quark b se desintegra en un quark u emitiendo un W⁻ virtual. El W⁻ luego se materializa en un par s̅d. El quark d̅ inicial es un espectador. (Nota: el diagrama muestra b̅d → u s̅ + u̅d, que sería B⁰ → K⁺ π⁻. La descripción es consistente con esto).",
    "filename": "52000001.png"
  },
  {
    "code": "52000002",
    "description": "Tree diagram B0→π+π- in SM",
    "explanation": "Física de sabores, quarks bottom. Diagrama de árbol para la desintegración del mesón B⁰ (bd̅) en un π⁺ (ud̅) y un π⁻ (d̅u). El quark b se desintegra en un quark u emitiendo un W⁻ virtual. El W⁻ luego se materializa en un par d̅u. El quark d̅ inicial es un espectador. (Nota: el diagrama muestra b̅d → u d̅ + u̅d, que sería B⁰ → π⁺ π⁻).",
    "filename": "52000002.png"
  },
  {
    "code": "52000004",
    "description": "Bs0 → J/ψ φ",
    "explanation": "Física de sabores, quarks bottom. Desintegración del mesón B⁰s (b̅s) en un J/ψ (cc̅) y un φ (ss̅). El quark b̅ se transforma en un c̅ emitiendo un W⁻ virtual (no mostrado, implícito en el vértice de cuatro fermiones o a través de un propagador W). El W⁻ luego produce un par cs̅. El quark s inicial es un espectador. El c y s̅ se combinan para formar el φ, y el c̅ y s inicial forman el J/ψ y el s espectador se combina con el s̅. De forma más simple, el b̅ decae a c̅cs̅, y el s espectador se combina.",
    "filename": "52000004.png"
  },
  {
    "code": "52000005",
    "description": "B̅s0 → J/ψ φ",
    "explanation": "Física de sabores, quarks bottom. Desintegración del mesón B̅⁰s (bs̅) en un J/ψ (cc̅) y un φ (ss̅). Este es el proceso conjugado de CP del 52000004. El quark b se transforma en un c emitiendo un W⁺ virtual, que produce c̅s. El s̅ inicial es espectador.",
    "filename": "52000005.png"
  },
  {
    "code": "52000006",
    "description": "B- → D̅0 K-",
    "explanation": "Física de sabores, quarks bottom. Desintegración del mesón B⁻ (bu̅) en un D̅⁰ (c̅u) y un K⁻ (s̅u). El quark b se desintegra en un quark c emitiendo un W⁻ virtual. El W⁻ se materializa en un par s̅u. El u̅ inicial es un espectador que se combina con el c para formar D̅⁰. La etiqueta 'D̅⁰ → [f]D' indica que el D̅⁰ puede luego mezclarse o decaer en un estado final específico [f]D.",
    "filename": "52000006.png"
  },
  {
    "code": "52000007",
    "description": "B- → D0 K-",
    "explanation": "Física de sabores, quarks bottom. Desintegración del mesón B⁻ (bu̅) en un D⁰ (cu̅) y un K⁻ (s̅u). Este es un proceso suprimido por CKM (comparado con b→c) o que ocurre a través de otros mecanismos como aniquilación o intercambio. El diagrama muestra al b transformándose en u y el W⁻ virtual (emitido por b) creando c s̅. El u̅ inicial es espectador. Este diagrama representa la desintegración donde el D⁰ se forma del quark c del W.",
    "filename": "52000007.png"
  },
  {
    "code": "52000008",
    "description": "B̅s0 → J/ψ h+h-",
    "explanation": "Física de sabores, quarks bottom. Desintegración del mesón B̅⁰s (bs̅) en un J/ψ (cc̅) y un par de hadrones cargados genéricos (h⁺h⁻), que podrían ser, por ejemplo, K⁺K⁻ o π⁺π⁻ en lugar de un φ. El mecanismo subyacente de la desintegración del quark b a c es similar al de B̅⁰s → J/ψ φ.",
    "filename": "52000008.png"
  },
  {
    "code": "52000011",
    "description": "Tree diagram Bs0→K+K- in SM",
    "explanation": "Física de sabores, quarks bottom. Diagrama de árbol para la desintegración del mesón B⁰s (b̅s) en un K⁺ (us̅) y un K⁻ (s̅u). El quark b̅ se desintegra en un quark u̅ emitiendo un W⁺ virtual. El W⁺ luego se materializa en un par us̅. El quark s inicial es un espectador. (Diagrama muestra b̅s → u̅s + us̅).",
    "filename": "52000011.png"
  },
  {
    "code": "52000012",
    "description": "Tree diagram Bs0→π+K- in SM",
    "explanation": "Física de sabores, quarks bottom. Diagrama de árbol para la desintegración del mesón B⁰s (b̅s) en un π⁺ (ud̅) y un K⁻ (s̅u). El quark b̅ se desintegra en un quark d̅ emitiendo un W⁺ virtual. El W⁺ luego se materializa en un par us̅. El quark s inicial es un espectador. (Diagrama muestra b̅s → d̅u + us̅).",
    "filename": "52000012.png"
  },
  {
    "code": "52000101",
    "description": "Tree diagram B+c→J/ψ τ ντ in SM",
    "explanation": "Física de sabores, quarks bottom. Diagrama de árbol para la desintegración semileptónica del mesón B⁺c (c̅b) en un J/ψ (cc̅), un leptón tau (τ⁺) y un neutrino tauónico (ντ). El quark b se desintegra en un quark c emitiendo un W⁺ virtual. El W⁺ luego se desintegra en el par τ⁺ντ. El quark c̅ inicial es un espectador y se combina con el c producido para formar el J/ψ.",
    "filename": "52000101.png"
  },
  {
    "code": "52100001",
    "description": "Box diagram of Bs0 → μ+ μ- in the Standard Model",
    "explanation": "Física de sabores, quarks bottom. Diagrama de caja que contribuye a la rara desintegración del mesón B⁰s (b̅s) en un par de muones (μ⁺μ⁻). Involucra el intercambio de dos bosones W (W⁺, W⁻) y quarks up (u, c, t) en el bucle. Los muones emergen de un neutrino (νμ) que también está en el bucle y se acopla a un W.",
    "filename": "52100001.png"
  },
  {
    "code": "52100002",
    "description": "B0 → K*0 μ+ μ- in SM via Box",
    "explanation": "Física de sabores, quarks bottom. Desintegración del mesón B⁰ (b̅d) en un K*⁰ (d̅s) y un par μ⁺μ⁻ a través de un diagrama de caja en el Modelo Estándar. El quark d es espectador. El b̅ se transforma en s̅. El bucle de caja involucra bosones W y quarks (u,c,t), con los muones originándose de un neutrino y un W.",
    "filename": "52100002.png"
  },
  {
    "code": "52100003",
    "description": "Bs0 → φ μ+ μ- in SM via Box",
    "explanation": "Física de sabores, quarks bottom. Desintegración del mesón B⁰s (b̅s) en un φ (s̅s) y un par μ⁺μ⁻ a través de un diagrama de caja en el Modelo Estándar. El quark s es espectador. El b̅ se transforma en s̅. El mecanismo de caja es similar a 52100001/2.",
    "filename": "52100003.png"
  },
  {
    "code": "52100004",
    "description": "Λb0 → Λ0 μ+ μ- in SM via Box",
    "explanation": "Física de sabores, quarks bottom. Desintegración del barión Λ⁰b (udb) en un barión Λ⁰ (uds) y un par μ⁺μ⁻ a través de un diagrama de caja en el Modelo Estándar. Los quarks u y d son espectadores. El quark b se transforma en un quark s. El mecanismo de caja es análogo a las desintegraciones de mesones B.",
    "filename": "52100004.png"
  },
  {
    "code": "52100101",
    "description": "Box diagram for Bs0 mixing with intermediate quarks",
    "explanation": "Física de sabores, quarks bottom. Diagrama de caja para la mezcla B⁰s-B̅⁰s. Involucra el intercambio de dos bosones W (W⁺W⁻) y quarks up (u, c, t) en el bucle. Los quarks externos son s y b̅ (para B⁰s) que se transforman en b y s̅ (para B̅⁰s).",
    "filename": "52100101.png"
  },
  {
    "code": "52100102",
    "description": "Box diagram for Bs0 mixing with intermediate W bosons",
    "explanation": "Física de sabores, quarks bottom. Otra representación del diagrama de caja para la mezcla B⁰s-B̅⁰s, con los bosones W (W⁺, W⁻) como propagadores externos del bucle y quarks/antiquarks (u,c,t y u̅,c̅,t̅) formando los lados internos.",
    "filename": "52100102.png"
  },
  {
    "code": "52100103",
    "description": "Box diagram for B0 mixing with intermediate quarks",
    "explanation": "Física de sabores, quarks bottom. Diagrama de caja para la mezcla B⁰-B̅⁰. Involucra el intercambio de dos bosones W (W⁺W⁻) y quarks up (u, c, t) en el bucle. Los quarks externos son d y b̅ (para B⁰) que se transforman en b y d̅ (para B̅⁰).",
    "filename": "52100103.png"
  },
  {
    "code": "52100104",
    "description": "Box diagram for B0 mixing with intermediate W bosons",
    "explanation": "Física de sabores, quarks bottom. Otra representación del diagrama de caja para la mezcla B⁰-B̅⁰, con los bosones W (W⁺, W⁻) como propagadores externos del bucle.",
    "filename": "52100104.png"
  },
  {
    "code": "52101001",
    "description": "Phases in Bs0 → J/ψ φ",
    "explanation": "Física de sabores, quarks bottom. Representación esquemática de las fases de amplitud involucradas en la desintegración B⁰s → J/ψ φ y su mezcla con B̅⁰s. La flecha superior representa la desintegración directa, la inferior la desintegración después de la mezcla. φM es la fase de mezcla, φD la fase de desintegración.",
    "filename": "52101001.png"
  },
  {
    "code": "52101002",
    "description": "Phases in B+/- → D K+/- → [f]D K+/-",
    "explanation": "Física de sabores, quarks bottom. Representación esquemática de las amplitudes de desintegración y fases para B⁻ → D⁰K⁻ y B⁻ → D̅⁰K⁻, donde D⁰/D̅⁰ luego decaen a un estado final común [f]D. rB y rD son las razones de las magnitudes de las amplitudes, δB, δD y γ son fases débiles y fuertes.",
    "filename": "52101002.png"
  },
  {
    "code": "52101003",
    "description": "Phases in Bs0 → J/ψ h+ h-",
    "explanation": "Física de sabores, quarks bottom. Similar a 52101001, representa las fases de amplitud en la desintegración B⁰s → J/ψ h⁺h⁻ y su mezcla.",
    "filename": "52101003.png"
  },
  {
    "code": "52200001",
    "description": "Penguin diagram of Bs0 → μ+ μ- in the Standard Model",
    "explanation": "Física de sabores, quarks bottom. Diagrama de pingüino que contribuye a la rara desintegración B⁰s (b̅s) → μ⁺μ⁻. El quark b̅ se transforma en s̅ emitiendo un bosón Z⁰ o un fotón virtual (γ, Z⁰), que luego se desintegra en μ⁺μ⁻. El Z⁰/γ es emitido desde un bucle de quarks up (u,c,t) y un bosón W.",
    "filename": "52200001.png"
  },
  {
    "code": "52200002",
    "description": "b → s γ in SM with mesons",
    "explanation": "Física de sabores, quarks bottom. Desintegración radiativa de pingüino b → sγ a nivel de quarks, dentro de un mesón B(0/s) que se transforma en un K*⁰ (o φ) y un fotón. El quark d (o s) es espectador. El bucle involucra quarks up (u̅,c̅,t̅) y un W⁺.",
    "filename": "52200002.png"
  },
  {
    "code": "52200003",
    "description": "B0 → K*0 μ+ μ- in SM via Penguin",
    "explanation": "Física de sabores, quarks bottom. Desintegración del mesón B⁰ (b̅d) en un K*⁰ (s̅d) y un par μ⁺μ⁻ a través de un diagrama de pingüino. El b̅ se transforma en s̅ emitiendo un Z⁰/γ virtual que decae a μ⁺μ⁻. El quark d es espectador. El bucle involucra quarks up y un W⁻.",
    "filename": "52200003.png"
  },
  {
    "code": "52200004",
    "description": "b → γ s in SM",
    "explanation": "Física de sabores, quarks bottom. Desintegración radiativa de pingüino b → sγ a nivel de quark. El quark b emite un fotón (γ) y se transforma en un quark s. Esto ocurre a través de un bucle que involucra un bosón W⁻ y quarks up (u,c,t).",
    "filename": "52200004.png"
  },
  {
    "code": "52200005",
    "description": "b → s l+l- in SM",
    "explanation": "Física de sabores, quarks bottom. Desintegración de pingüino b → sl⁺l⁻ a nivel de quark. El quark b emite un fotón virtual o Z⁰ que se transforma en un par leptón-antileptón (l⁺l⁻) y se convierte en un quark s. El bucle involucra un bosón W⁻ y quarks up (u,c,t).",
    "filename": "52200005.png"
  },
  {
    "code": "52200101",
    "description": "Penguin diagram for Bs0 → φ φ",
    "explanation": "Física de sabores, quarks bottom. Diagrama de pingüino para la desintegración B⁰s (b̅s) → φ(s̅s)φ(s̅s). El quark b̅ se transforma en s̅ emitiendo un gluón (implícito en la creación del par s̅s del pingüino) o Z⁰/γ que produce un par s̅s. El quark s espectador se combina con el otro s̅s.",
    "filename": "52200101.png"
  },
  {
    "code": "52200102",
    "description": "Photonic color-suppressed Penguin diagram for Bs0 → K+ K-",
    "explanation": "Física de sabores, quarks bottom. Diagrama de pingüino fotónico suprimido por color para B⁰s (b̅s) → K⁺(us̅)K⁻(s̅u). El b̅ se transforma en d̅ (no mostrado, debería ser s̅ para K⁻), y un fotón del bucle de pingüino crea el par uu̅. Es un proceso complejo de reordenamiento de quarks.",
    "filename": "52200102.png"
  },
  {
    "code": "52200103",
    "description": "Photonic color-suppressed Penguin diagram for Bs0 → π+ K-",
    "explanation": "Física de sabores, quarks bottom. Diagrama de pingüino fotónico suprimido por color para B⁰s (b̅s) → π⁺(ud̅)K⁻(s̅u). El b̅ se transforma en d̅, y un fotón del bucle crea el par uu̅.",
    "filename": "52200103.png"
  },
  {
    "code": "52200104",
    "description": "Photonic color-suppressed Penguin diagram for B0 → K+ π-",
    "explanation": "Física de sabores, quarks bottom. Diagrama de pingüino fotónico suprimido por color para B⁰ (b̅d) → K⁺(us̅)π⁻(d̅u). El b̅ se transforma en s̅, y un fotón del bucle crea el par uu̅.",
    "filename": "52200104.png"
  },
  {
    "code": "52200105",
    "description": "Photonic color-suppressed Penguin diagram for B0 → π+ π-",
    "explanation": "Física de sabores, quarks bottom. Diagrama de pingüino fotónico suprimido por color para B⁰ (b̅d) → π⁺(ud̅)π⁻(d̅u). El b̅ se transforma en d̅, y un fotón del bucle crea el par uu̅.",
    "filename": "52200105.png"
  },
  {
    "code": "52200111",
    "description": "Higher order tree decay for Bs0 → π+ π-",
    "explanation": "Física de sabores, quarks bottom. Diagrama de árbol de orden superior para B⁰s (b̅s) → π⁺(ud̅)π⁻(d̅u). Muestra la aniquilación del b̅s en un W virtual que luego produce ud̅, y un gluón emitido crea otro par dd̅ (uno de los d̅ se combina con u, el otro d̅ con el s que se transforma en u). Es un proceso de aniquilación con emisión de gluón.",
    "filename": "52200111.png"
  },
  {
    "code": "52200113",
    "description": "Internal tree diagram for Bs0 → π+ π-",
    "explanation": "Física de sabores, quarks bottom. Diagrama de árbol interno (o de intercambio W) para B⁰s (b̅s) → π⁺(ud̅)π⁻(d̅u). El b̅ y el s intercambian un bosón W, transformándose en d̅ y u respectivamente. Estos luego se combinan con un par u̅d creado a partir del vacío o de un gluón.",
    "filename": "52200113.png"
  },
  {
    "code": "60100001",
    "description": "Single top in tW channel",
    "explanation": "Física del top, producción. Producción de un quark top (t) aislado asociado con un bosón W⁻. Un gluón (g) se divide en un par bb̅. El quark b interactúa con un W⁻ (proveniente de la desintegración de otro partón o como parte del estado inicial) para producir el quark top (t). Alternativamente, gb → tW⁻.",
    "filename": "60100001.png"
  },
  {
    "code": "60100002",
    "description": "Single top in s channel",
    "explanation": "Física del top, producción. Producción de un quark top (t) aislado en el canal s. Un par quark-antiquark (q q̅') de sabores ligeros (por ejemplo, ud̅) se aniquila en un bosón W⁺ virtual (W⁺*), el cual luego se desintegra en un quark top (t) y un antiquark bottom (b̅).",
    "filename": "60100002.png"
  },
  {
    "code": "60100004",
    "description": "Single top t-channel",
    "explanation": "Física del top, producción. Producción de un quark top (t) aislado en el canal t. Un quark ligero (q) interactúa con un quark bottom (b) mediante el intercambio de un bosón W⁺. El quark ligero se convierte en otro quark ligero (q') y el quark bottom se convierte en un quark top (t).",
    "filename": "60100004.png"
  },
  {
    "code": "71200001",
    "description": "μ→3e diagram in SUSY",
    "explanation": "Supersimetría (SUSY), Desintegración. Diagrama para la desintegración μ → e⁺e⁻e (muón a tres electrones), que está prohibida o extremadamente suprimida en el Modelo Estándar pero puede ocurrir en modelos SUSY. Involucra partículas supersimétricas como sleptones (ẽ, μ̃) y gauginos (χ̃⁰, χ̃⁺) en bucles o como mediadores.",
    "filename": "71200001.png"
  },
  {
    "code": "71200002",
    "description": "τ→3μ diagram in SUSY",
    "explanation": "Supersimetría (SUSY), Desintegración. Diagrama para la desintegración τ → μ⁺μ⁻μ (tau a tres muones), similar al anterior, prohibida o muy suprimida en el SM pero posible en SUSY a través de mediadores o bucles de partículas supersimétricas.",
    "filename": "71200002.png"
  },
  {
    "code": "71200003",
    "description": "τ→3μ diagram in MSSM",
    "explanation": "Supersimetría (SUSY), Desintegración. Específicamente, la desintegración τ → μ⁺μ⁻μ en el Contexto del Modelo Estándar Supersimétrico Mínimo (MSSM). El mecanismo es similar a 71200002, involucrando sleptones y gauginos/higssinos del MSSM.",
    "filename": "71200003.png"
  },
  {
    "code": "81002001",
    "description": "μ→3e with Z prime",
    "explanation": "Más Allá del Modelo Estándar (BSM), 4ª generación/Nuevos Bosones de Gauge. Desintegración μ → e⁺e⁻e mediada por un bosón Z' (Z prima), un bosón de gauge neutro hipotético adicional. El Z' se acopla a los leptones y permite esta transición que viola el sabor leptónico.",
    "filename": "81002001.png"
  },
  {
    "code": "81002101",
    "description": "τ→3μ with Z prime",
    "explanation": "Más Allá del Modelo Estándar (BSM), 4ª generación/Nuevos Bosones de Gauge. Desintegración τ → μ⁺μ⁻μ mediada por un bosón Z' hipotético, similar a la desintegración del muón pero para el tau.",
    "filename": "81002101.png"
  },
  {
    "code": "85002001",
    "description": "μ→3e penguin diagram in a little Higgs model",
    "explanation": "Más Allá del Modelo Estándar (BSM), Little Higgs. Diagrama de tipo pingüino para la desintegración μ → e⁺e⁻e en un modelo de Little Higgs. Involucra nuevas partículas pesadas (como fermiones top pesados T, o nuevos bosones de gauge X, Ni) en el bucle, y el par e⁺e⁻ se origina de un bosón Z⁰ o un fotón que se acopla al bucle.",
    "filename": "85002001.png"
  },
  {
    "code": "85002002",
    "description": "μ→3e penguin diagram in a little Higgs model",
    "explanation": "Más Allá del Modelo Estándar (BSM), Little Higgs. Otro diagrama de tipo pingüino para μ → e⁺e⁻e en un modelo de Little Higgs. Aquí, el par e⁺e⁻ se origina de un bosón escalar neutro (φ) que se acopla a las nuevas partículas (Ni) en el bucle, y este escalar luego se acopla a un γ*/Z/Z' que produce el par e⁺e⁻.",
    "filename": "85002002.png"
  },
  {
    "code": "85002003",
    "description": "μ→3e penguin diagram in a little Higgs model",
    "explanation": "Más Allá del Modelo Estándar (BSM), Little Higgs. Otro diagrama de pingüino para μ → e⁺e⁻e. El muón se convierte en un electrón (e⁺, si es μ⁺ → e⁺e⁺e⁻) y una partícula pesada (Ni), que luego interactúa con una partícula X para producir el par e⁺e⁻ adicional a través de un γ*/Z.",
    "filename": "85002003.png"
  },
  {
    "code": "85002004",
    "description": "μ→3e box diagram in a little Higgs model",
    "explanation": "Más Allá del Modelo Estándar (BSM), Little Higgs. Diagrama de caja para la desintegración μ → e⁺e⁻e en un modelo de Little Higgs. Involucra el intercambio de nuevas partículas pesadas (Nj, Ni, y bosones X) en el bucle.",
    "filename": "85002004.png"
  },
  {
    "code": "85002101",
    "description": "τ→3μ penguin diagram in a little Higgs model",
    "explanation": "Más Allá del Modelo Estándar (BSM), Little Higgs. Diagrama de pingüino para la desintegración τ → μ⁺μ⁻μ, análogo a 85002001 pero para el tau y muones.",
    "filename": "85002101.png"
  },
  {
    "code": "85002102",
    "description": "τ→3μ penguin diagram in a little Higgs model",
    "explanation": "Más Allá del Modelo Estándar (BSM), Little Higgs. Diagrama de tipo pingüino para la desintegración τ → μ⁺μ⁻μ, análogo a 85002002. Involucra un escalar (φ) y partículas pesadas (Ni) en el bucle, con el par μ⁺μ⁻ final originándose de un γ*/Z/Z'.",
    "filename": "85002102.png"
  },
  {
    "code": "85002103",
    "description": "τ→3μ penguin diagram in a little Higgs model",
    "explanation": "Más Allá del Modelo Estándar (BSM), Little Higgs. Diagrama de pingüino para la desintegración τ → μ⁺μ⁻μ, análogo a 85002003. El tau se convierte en un muón y una partícula pesada (Ni), que luego interactúa con X para producir el par μ⁺μ⁻ adicional vía γ*/Z.",
    "filename": "85002103.png"
  },
  {
    "code": "85002104",
    "description": "τ→3μ box diagram in a little Higgs model",
    "explanation": "Más Allá del Modelo Estándar (BSM), Little Higgs. Diagrama de caja para la desintegración τ → μ⁺μ⁻μ, análogo a 85002004. Involucra el intercambio de nuevas partículas pesadas (Nj, Ni, y bosones X) en el bucle.",
    "filename": "85002104.png"
  },
  {
    "code": "86002001",
    "description": "μ→3e penguin diagram with leptoquark",
    "explanation": "Más Allá del Modelo Estándar (BSM), Leptoquark. Diagrama de pingüino para la desintegración μ → e⁺e⁻e mediada por leptoquarks (S). Un leptoquark es una partícula hipotética que lleva números cuánticos tanto de leptón como de barión. Aquí, el muón interactúa con un quark (qi) para formar un leptoquark, que luego produce un electrón y el par e⁺e⁻ a través de un γ*/Z.",
    "filename": "86002001.png"
  },
  {
    "code": "86002002",
    "description": "μ→3e penguin diagram with leptoquark",
    "explanation": "Más Allá del Modelo Estándar (BSM), Leptoquark. Otro diagrama de pingüino para μ → e⁺e⁻e con leptoquarks (S). Similar al anterior, pero la radiación del γ*/Z que produce el par e⁺e⁻ ocurre desde una línea diferente del bucle del leptoquark.",
    "filename": "86002002.png"
  },
  {
    "code": "86002003",
    "description": "μ→3e box diagram with leptoquark",
    "explanation": "Más Allá del Modelo Estándar (BSM), Leptoquark. Diagrama de caja para la desintegración μ → e⁺e⁻e involucrando leptoquarks (S) y quarks (qi, qj) en el bucle.",
    "filename": "86002003.png"
  },
  {
    "code": "86002101",
    "description": "τ→3μ penguin diagram with leptoquark",
    "explanation": "Más Allá del Modelo Estándar (BSM), Leptoquark. Diagrama de pingüino para la desintegración τ → μ⁺μ⁻μ mediada por leptoquarks (S), análogo a 86002001.",
    "filename": "86002101.png"
  },
  {
    "code": "86002102",
    "description": "τ→3μ penguin diagram with leptoquark",
    "explanation": "Más Allá del Modelo Estándar (BSM), Leptoquark. Otro diagrama de pingüino para τ → μ⁺μ⁻μ con leptoquarks (S), análogo a 86002002.",
    "filename": "86002102.png"
  },
  {
    "code": "86002103",
    "description": "τ→3μ box diagram with leptoquark",
    "explanation": "Más Allá del Modelo Estándar (BSM), Leptoquark. Diagrama de caja para la desintegración τ → μ⁺μ⁻μ involucrando leptoquarks (S) y quarks (qi, qj) en el bucle, análogo a 86002003.",
    "filename": "86002103.png"
  },
  {
    "code": "89000001",
    "description": "WIMP scatter via Z0 on nucleus",
    "explanation": "Más Allá del Modelo Estándar (BSM), Materia Oscura General. Scattering de una Partícula Masiva de Interacción Débil (WIMP, χ), candidata a materia oscura, con un núcleo (N). La interacción está mediada por el intercambio de un bosón Z⁰.",
    "filename": "89000001.png"
  },
  {
    "code": "90000001",
    "description": "muon decay",
    "explanation": "Misceláneo. Desintegración de un muón negativo (μ⁻) en un electrón (e⁻), un antineutrino electrónico (ν̅e) y un neutrino muónico (νμ). Esta es una interacción débil mediada por un bosón W⁻.",
    "filename": "90000001.png"
  },
  {
    "code": "90000002",
    "description": "neutron beta decay",
    "explanation": "Misceláneo. Desintegración beta de un neutrón (n, compuesto por udd) en un protón (p, compuesto por uud), un electrón (e⁻) y un antineutrino electrónico (ν̅e). A nivel de quarks, un quark down (d) del neutrón se convierte en un quark up (u) emitiendo un bosón W⁻, que luego decae en e⁻ν̅e.",
    "filename": "90000002.png"
  },
  {
    "code": "90000003",
    "description": "τ- → μ- ντ ν̅μ",
    "explanation": "Misceláneo. Desintegración de un leptón tau negativo (τ⁻) en un muón negativo (μ⁻), un neutrino tauónico (ντ) y un antineutrino muónico (ν̅μ). Mediada por un bosón W⁻.",
    "filename": "90000003.png"
  },
  {
    "code": "90000004",
    "description": "τ- → e- ντ ν̅e",
    "explanation": "Misceláneo. Desintegración de un leptón tau negativo (τ⁻) en un electrón negativo (e⁻), un neutrino tauónico (ντ) y un antineutrino electrónico (ν̅e). Mediada por un bosón W⁻.",
    "filename": "90000004.png"
  },
  {
    "code": "90000005",
    "description": "QED correction on e",
    "explanation": "Misceláneo. Corrección de la electrodinámica cuántica (QED) al propagador de un electrón (e⁻). Un electrón emite y reabsorbe un fotón virtual (γ), formando un bucle. Esto contribuye a la autoenergía del electrón.",
    "filename": "90000005.png"
  },
  {
    "code": "90000006",
    "description": "QED charge screening",
    "explanation": "Misceláneo. Apantallamiento de la carga en QED. Un fotón virtual (γ) se propaga y crea un par electrón-positrón virtual que luego se aniquila de nuevo en un fotón. Esto modifica la fuerza de la interacción electromagnética a diferentes escalas de energía (constante de acoplamiento variable).",
    "filename": "90000006.png"
  },
  {
    "code": "90000007",
    "description": "QCD color screening",
    "explanation": "Misceláneo. Apantallamiento del color en la cromodinámica cuántica (QCD). Un gluón (g) se propaga y crea un par quark-antiquark virtual que luego se aniquila de nuevo en un gluón. Similar al apantallamiento de carga en QED, esto contribuye a la constante de acoplamiento variable de la QCD.",
    "filename": "90000007.png"
  },
  {
    "code": "90000010",
    "description": "QCD radiation",
    "explanation": "Misceláneo. Radiación de un gluón (g) por un quark (q) o antiquark (q̅). Un quark interactúa (o simplemente se propaga) y emite un gluón. Es un vértice fundamental de la QCD.",
    "filename": "90000010.png"
  },
  {
    "code": "90000101",
    "description": "π+ → μ+νμ (e+νe)",
    "explanation": "Misceláneo. Desintegración de un pion positivo (π⁺, compuesto por ud̅) en un muon positivo (μ⁺) y un neutrino muónico (νμ), o (con menor probabilidad) en un positrón (e⁺) y un neutrino electrónico (νe). El quark u y el antiquark d̅ se aniquilan en un bosón W⁺ virtual, que luego decae en el par leptónico.",
    "filename": "90000101.png"
  }
]

# --- Diagram Image Base Directory ---
# This path might need to be adjusted based on the final project structure
# or be configurable by the main application.
# For now, it assumes a "feynman_presets/feynman_png" subdirectory relative to
# where feynman_data.py is located, or relative to the CWD if imported directly.
# A more robust solution might involve passing this from main_app.py or a config file.

# Attempt to find the directory relative to this file's location
_current_file_dir = os.path.dirname(os.path.abspath(__file__))
DIAGRAM_IMAGE_BASE_DIR = os.path.join(_current_file_dir, "feynman_presets", "feynman_png")

# Fallback if the above doesn't work (e.g., when run in a different context)
if not os.path.isdir(DIAGRAM_IMAGE_BASE_DIR):
    DIAGRAM_IMAGE_BASE_DIR = os.path.join(os.getcwd(), "feynman_presets", "feynman_png")

# --- END OF FILE feynman_data.py ---