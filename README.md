# PhysDeck

**Laboratorio interactivo de simulación de física computacional**

PhysDeck es una suite de aplicaciones integradas bajo una única interfaz gráfica (Tkinter/Python) que cubre desde física de partículas hasta diseño computacional de materiales. Funciona como herramienta educativa y como banco de pruebas para cálculos de primeros principios.

---

## Módulos

| Módulo | Descripción | Rigor científico |
|--------|-------------|-----------------|
| **Motor de Diseño de Materiales** | Algoritmo genético + relajación CHGNet (ML) o Quantum ESPRESSO (DFT) para descubrir nuevos cristales | Alto: CHGNet es un potencial de ML de estado del arte; DFT con PBE es estándar en ciencia de materiales |
| **Visor de Diagramas de Feynman** | Galería de ~200 diagramas de QFT con explicaciones | Alto: diagramas generados con FeynMP/TikZ-Feynman |
| **Simulador CORSIKA** | Interfaz para simular cascadas atmosféricas de rayos cósmicos | Alto: CORSIKA es el código estándar de la comunidad (DESY/KIT) |
| **Creador de Simulaciones QM** | GUI para resolver la ecuación de Schrödinger en 1D/2D/3D con QMSolve | Alto: QMSolve resuelve la TISE y TDSE mediante diferencias finitas |
| **Simulador de Explosiones** | Modela efectos de detonaciones sobre mapa de España | Medio-alto: usa leyes de escala de Glasstone & Dolan y modelo de Pasquill-Gifford |
| **Explorador de Fractales** | Lanzador interactivo de XaoS con panel de control | N/A: XaoS es el motor fractal |
| **Módulo Nuclear (motor)** | Energía de enlace por la fórmula semi-empírica de Weizsäcker | Alto: coeficientes SEMF estándar de la literatura |
| **Módulo de Reacciones (motor)** | Predictor de productos basado en reglas + energías PySCF | Medio: predicción de productos es heurística; cálculos de energía con HF/STO-3G son reales pero de bajo nivel de teoría |
| **Módulo de Química Exótica (motor)** | Propiedades especulativas de elementos superpesados (Z > 118) | Bajo-medio: predicciones **cualitativas**, marcadas explícitamente como especulativas por la imposibilidad de verificación experimental |

---

## Instalación

### Prerequisitos del sistema (Arch Linux)

```bash
sudo pacman -Syu --needed \
    git base-devel tk \
    xdotool \
    quantum-espresso
```

> **`xdotool`** es obligatorio para que el módulo XaoS funcione. `quantum-espresso` es necesario para el modo de cálculo DFT del Motor de Materiales.

### Miniconda / Conda

Si no tienes Conda instalado:

```bash
# Instalar yay si no lo tienes
git clone https://aur.archlinux.org/yay.git && cd yay && makepkg -si --noconfirm && cd .. && rm -rf yay

# Instalar Miniconda
yay -S --noconfirm miniconda3

# Inicializar para tu shell (fish, bash, zsh...)
/opt/miniconda3/bin/conda init fish   # o bash / zsh
```

Cierra y abre una nueva terminal después de `conda init`.

### Entorno Python

Clona el repositorio y crea el entorno desde el archivo de definición:

```bash
git clone https://github.com/TU_USUARIO/physdeck
cd physdeck

conda env create -f environment.yml
conda activate physdeck
```

> Si ya tenías un entorno `physdeck` de una instalación anterior:
> ```bash
> conda deactivate
> conda env remove -n physdeck
> conda env create -f environment.yml
> conda activate physdeck
> ```

El entorno incluye: Python 3.10, NumPy, SciPy, Matplotlib, PyMatGen, ASE, PyXtal, RDKit, PySCF, PyTorch, CHGNet, QMSolve.

---

### Software externo opcional

Algunos módulos requieren programas externos que no se pueden distribuir con el repositorio.

#### XaoS : Explorador de Fractales

```bash
sudo pacman -S --needed xaos
```

#### Quantum ESPRESSO : Cálculo DFT

Normalmente ya instalado con el paso de prerrequisitos (`quantum-espresso` en los repos oficiales de Arch). Verifica con:

```bash
pw.x --version
```

Si prefieres compilarlo manualmente, descárgalo desde [quantum-espresso.org](https://www.quantum-espresso.org/) y añade el directorio `bin/` al `PATH`.

Descarga los pseudopotenciales que necesites desde la [SSSP Library](https://www.materialscloud.org/discover/sssp/table/precision) (formato `.UPF`) y colócalos en una carpeta. Apunta a ella con la variable de entorno `QE_PSEUDO_DIR` (ver sección siguiente).

#### CORSIKA : Simulador de Cascadas Atmosféricas

CORSIKA requiere registro gratuito y compilación manual:

1. Regístrate y descarga desde [www.iap.kit.edu/corsika](https://www.iap.kit.edu/corsika/)
2. Compila con la configuración deseada (hadronic interaction model, etc.)
3. El ejecutable resultante suele llamarse `corsika77500Linux_EPOS_urqmd` o similar
4. Define las variables de entorno `CORSIKA_DIR` y `CORSIKA_EXE` (ver abajo)

##### Compilar con soporte Cherenkov

Sin soporte Cherenkov, la columna `CHERENKOV` del archivo `.long` solo contiene ceros y la pestaña correspondiente en el análisis de cascadas lo indica. Para habilitarlo hay que recompilar con `--enable-CERENKOV`:

```bash
cd /ruta/a/corsika-77500   # directorio raíz del código fuente

./configure \
  --enable-PLOTSH2 \
  --enable-CERENKOV \
  CORTIMELIB=TIMEAUTO \
  CORDETECTOR=HORIZONTAL \
  CORHEMODEL=EPOS \
  CORLEMODEL=URQMD \
  --prefix=$(pwd) \
  --bindir=$(pwd)/run \
  --libdir=$(pwd)/lib/unknown

make -j$(nproc)
make install
```

El ejecutable resultante tiene el mismo nombre (`corsika77500Linux_EPOS_urqmd`); solo necesitas actualizar la variable de entorno `CORSIKA_EXE` si cambias la ruta.

> **Nota:** PhysDeck añade automáticamente las tarjetas `CERARY`, `CWAVLG` y `CERFIL` a la tarjeta de entrada, así como `ELMFLG T T` (necesario para que EGS simule el transporte electromagnético que genera fotones Cherenkov). Si el ejecutable **no** incluye soporte Cherenkov estas tarjetas son ignoradas sin errores, pero la columna del `.long` permanecerá en cero.

#### Mayavi : Visualización 3D (opcional)

Necesario solo para los presets de QMSolve en **3 dimensiones** (renderizado volumétrico interactivo). Si no está instalado, los scripts 3D calculan los autoestados igualmente y muestran un mensaje informativo en lugar de la visualización.

```bash
# Instalar en el entorno conda (requiere vtk y PyQt)
conda activate physdeck
pip install mayavi PyQt5
```

> Sin mayavi, toda la funcionalidad 1D/2D y los cálculos 3D funcionan con normalidad. Solo se omite la renderización 3D interactiva.

#### ORCA : Química Cuántica (opcional)

Necesario solo si utilizas el Módulo C con cálculos de calidad ORCA:

1. Descarga gratis desde [orcaforum.kofo.mpg.de](https://orcaforum.kofo.mpg.de/) (requiere registro)
2. Descomprime en una ruta permanente (p.ej. `~/software/orca/`)
3. Define `ORCA_COMMAND` apuntando al ejecutable `orca`

---

### Variables de entorno

Crea un archivo `~/.config/physdeck/env.sh` (o equivalente en tu shell) con las rutas a los programas externos que hayas instalado. PhysDeck las leerá automáticamente al inicio:

```bash
# Quantum ESPRESSO : si no está en PATH
export PWSCF_COMMAND=/ruta/a/pw.x

# Pseudopotenciales para QE
export QE_PSEUDO_DIR=~/qe_pseudos

# CORSIKA
export CORSIKA_DIR=~/corsika/run
export CORSIKA_EXE=corsika77500Linux_EPOS_urqmd

# ORCA (si instalado manualmente)
export ORCA_COMMAND=~/software/orca/orca

# Materials Project API (opcional, para búsqueda de materiales de referencia)
export MP_API_KEY=tu_clave_aqui
```

> Si no defines estas variables, PhysDeck buscará los ejecutables en el `PATH` del sistema. Los módulos que dependan de software no encontrado mostrarán un error descriptivo en lugar de fallar silenciosamente.

---

## Ejecutar PhysDeck

```bash
conda activate physdeck
cd physdeck
python physdeck_main_app.py
```

Se mostrará una pantalla de bienvenida y a continuación el menú principal.

---

## Descripción de módulos y controles

### Motor de Diseño de Materiales

Implementa un algoritmo genético para buscar estructuras cristalinas con propiedades objetivo. Tres modos de cálculo:

- **Rápido** : normalización de volumen. Sin cálculo energético real, útil solo para pruebas de flujo.
- **Equilibrado (recomendado)** : relajación con el potencial de Machine Learning **CHGNet** (Crystal Hamiltonian Graph Network, Deng et al. 2023). Preciso para óxidos y calcogenuros; limitado para metales de transición exóticos.
- **Preciso** : cálculo DFT con **Quantum ESPRESSO** (PBE-GGA, norma conservadora). Lento pero riguroso.

Las propiedades calculadas son: densidad, energía de cohesión, dureza estimada y energía ML por átomo.

La pestaña **Convergencia GA** muestra en tiempo real la curva del mejor fitness por generación. El cálculo se ejecuta en un hilo de fondo; la gráfica se actualiza automáticamente cada 400 ms.

> **Nota sobre la dureza:** el cálculo de dureza usa un modelo semi-empírico basado en densidad atómica y electronegatividad. Es un estimador de primer orden; para valores publicables se recomienda usar modelos ML especializados (p.ej. MechML) o cálculos elásticos DFT.

### Visor de Diagramas de Feynman

Galería de ~170 diagramas de procesos del Modelo Estándar: QCD (producción de quarks, jets), QED, interacciones electrodébiles, violación de CP, diagramas de bucle (penguins), decaimientos de mesones B y D, producción del bosón de Higgs, y procesos de BSM.

Navega con las flechas del teclado o el menú de salto de página. Cada diagrama incluye notación de proceso, explicación del canal de scattering y referencias a los vértices involucrados.

Atajos de teclado:
- `←` / `→` : diagrama anterior / siguiente
- `Ctrl+F` : abre el buscador de diagramas con filtrado en tiempo real

### Simulador CORSIKA

Genera tarjetas de entrada CORSIKA a partir de los parámetros seleccionados (tipo de partícula primaria, energía, modelo hadrón-nucleón) y ejecuta la simulación. Muestra el output en tiempo real.

**Requiere CORSIKA instalado y las variables `CORSIKA_DIR` / `CORSIKA_EXE` definidas.**

Partículas disponibles: protón, núcleos ligeros (He, C, O, Fe), fotones, muones y decenas de partículas secundarias según la tabla de códigos CORSIKA 7.

### Creador de Simulaciones Cuánticas (QMSolve)

GUI para construir y ejecutar dinámicamente simulaciones de la ecuación de Schrödinger en 1D, 2D y 3D usando **QMSolve**. Incluye presets listos para ejecutar:

**Autoestados (TISE):** oscilador armónico 1D/2D/3D, partícula en caja, pozo doble, fermiones interactuantes, átomo de hidrógeno, dihidrógeno catiónico H₂⁺, campo magnético (niveles de Landau).

**Evolución temporal (TDSE):** paquete de onda en barrera, doble rendija, órbita ciclotrón, dispersión en red 2D, túnel resonante.

### Simulador de Efectos Catastróficos

Modela los efectos de explosiones sobre el mapa de España. **Soporta:**

- Dispositivos nucleares (fisión, fusión termonuclear, bomba de neutrones) con radiación ionizante prompt y fallout
- Explosiones convencionales (TNT, VCE : Vapour Cloud Explosion)
- Accidentes en centrales nucleares (dispersión de radionucleidos: Cs-137, I-131, Sr-90...)

**Modelos físicos empleados:**
- Radios de sobrepresión: ley de escala cúbica de Hopkinson-Cranz con coeficientes de Glasstone & Dolan (1977), validados experimentalmente
- Radio de bola de fuego: escala cúbica R = 48 × W^(1/3) m (airburst); nota: la escala más precisa para rendimientos > 100 kt es R ∝ W^0.4
- Radiación térmica: ley del inverso del cuadrado con atenuación atmosférica por visibilidad (Pasquill)
- Radiación ionizante prompt: escala empírica Y^0.22 (aproximación de Brode 1968)
- Dispersión atmosférica (accidentes nucleares): modelo gaussiano de Pasquill-Gifford con clases de estabilidad A-F

Cada círculo de efecto sobre el mapa muestra un tooltip al pasar el cursor, con el nombre del efecto, el radio calculado y la consecuencia física asociada. El botón **Exportar PNG** guarda la vista actual con leyenda.

> **Aviso:** Esta herramienta tiene propósito exclusivamente educativo. Los modelos son simplificaciones adecuadas para ilustrar los órdenes de magnitud de los efectos; no son apropiados para planificación de emergencias real.

### Explorador de Fractales (XaoS)

Lanza XaoS y muestra un panel flotante de control:

| Botón | Acción |
|-------|--------|
| 🎨 Paleta | Cicla al siguiente esquema de colores |
| 🔀 Fractal | Salta a un tipo de fractal aleatorio |
| ✕ Salir | Cierra XaoS y vuelve a PhysDeck |

Dentro de XaoS, los controles propios funcionan con normalidad (zoom con rueda del ratón, arrastre para navegar, tecla `Q` para salir : PhysDeck se restaura automáticamente).

**Requiere `xdotool` instalado** (`sudo pacman -S xdotool`).

---

## Validez científica y limitaciones conocidas

| Aspecto | Limitación |
|---------|------------|
| Dureza (Motor de Materiales) | Modelo semi-empírico; no publicable sin validación adicional |
| Cinética de reacciones (Módulo C) | Uso del principio de Brønsted-Evans-Polanyi con ΔE ≈ ΔG; ignora contribuciones entrópicas |
| Química exótica (Módulo D) | Predicciones **especulativas** para Z > 118; sin validación experimental posible |
| Bola de fuego nuclear | Usa escala W^(1/3); subestima ~30% para rendimientos > 100 kt (correcta: W^0.4) |
| PySCF en Módulo C | Nivel de teoría HF/STO-3G; útil para comparar tendencias, no para valores absolutos precisos |
| CHGNet | Entrenado principalmente en oxides/calcogenures del Materials Project; menor precisión para sistemas con H o metales de transición exóticos |

---

## Tests

PhysDeck incluye una batería de **349 tests** organizados en tres niveles (180 en T1, 125 en T2, 44 en T3):

| Tier | Descripción | Comando |
|------|-------------|---------|
| T1 : rápidos | Pure Python, sin deps externas (`< 30 s`) | `conda run -n physdeck python tests/run_tests.py --fast` |
| T2 : medio | Requiere rdkit / pyscf / pymatgen del entorno conda (`< 2 min`) | `conda run -n physdeck python tests/run_tests.py --medium` |
| T3 : lentos | Simulaciones largas (hasta 10 min) | `conda run -n physdeck python tests/run_tests.py` |

Módulos cubiertos: Motor A–D, Feynman, CORSIKA, QMSolve (scripts), parsers QE, calculadores de propiedades, utils de estructura, utils QM (PySCF), XaoS e ImageViewer.

```bash
# Ejecutar solo T1 (no requiere conda)
python tests/run_tests.py --fast

# Ejecutar T1+T2 (requiere el entorno physdeck activo o conda run)
conda run -n physdeck python tests/run_tests.py --medium

# Ejecutar solo un módulo
conda run -n physdeck python tests/run_tests.py --medium --module test_motor_A

# Ejecutar un test específico por ID
conda run -n physdeck python tests/run_tests.py --id T05.A01

# Ver todos los tests disponibles
conda run -n physdeck python tests/run_tests.py --list
```

Los informes JSON con todos los resultados se guardan en `tests/reports/`.

---

## Troubleshooting

### `LibMambaUnsatisfiableError` al crear el entorno

Elimina el entorno anterior y recréalo:

```bash
conda deactivate
conda env remove -n physdeck
conda env create -f environment.yml
```

### XaoS no responde al panel de control

Verifica que `xdotool` está instalado (`xdotool version`) y que la variable `DISPLAY` está definida (`echo $DISPLAY` debe devolver `:0` o similar). En compositors Wayland, XaoS corre bajo XWayland : esto es normal y soportado.

### Error `SIGSEGV` en el Motor de Materiales (modo ML)

El algoritmo genético puede generar ocasionalmente estructuras con átomos solapados que causan un fallo en CHGNet. La versión actual de `relax_utils.py` descarta estas estructuras antes de enviárselas al motor ML. Si persiste, actualiza el repositorio.

### CORSIKA no encuentra el ejecutable

Define las variables de entorno:

```bash
export CORSIKA_DIR=/ruta/a/corsika/run
export CORSIKA_EXE=corsika77500Linux_EPOS_urqmd   # ajusta al nombre de tu compilación
```

