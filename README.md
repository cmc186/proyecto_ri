# Segmentación Semántica del Entorno

Proyecto final de la asignatura **Robótica Inteligente** del Grado en Ingeniería en Inteligencia Artificial (Universidad de Alicante).

Pipeline en **ROS 2** que toma las imágenes de las cámaras de un sensor Alphasense, las preprocesa, las corrige de la distorsión *fisheye*, aplica **segmentación semántica con YOLO** y utiliza esa segmentación para:

1. **Colorear la imagen** con la paleta de clases (estilo Cityscapes).
2. **Colorear la nube de puntos del LiDAR**, proyectando los puntos sobre la imagen segmentada y acumulándolos en el marco `odom` con una trayectoria de referencia (ground truth).

El pipeline se lanza de forma independiente para las cámaras **0** y **2**.

## Arquitectura

```mermaid
flowchart LR
    BAG[("rosbag<br/>/alphasense_driver_ros/cam{i}/debayered/image/compressed")]
    RIP["raw_image_pipeline_ros<br/>(balance de blancos)"]
    DATA["data_package<br/>pubsub<br/>(corrección fisheye)"]
    SEG["segmentation_package<br/>yolo_semantic"]
    COL["own_coloring<br/>coloring_semantic"]
    LID["lidar<br/>lidar_color"]
    SCAN[("/rko_lio/deskewed_scan")]

    BAG --> RIP
    RIP -- "/raw_image_pipeline/cam{i}/color/image" --> DATA
    DATA -- "processed_data_cam_{i}<br/>(ImgBytes)" --> SEG
    DATA -- "processed_data_cam_{i}" --> COL
    SEG -- "sem_seg_YOLO_cam_{i}<br/>(ImgSemSeg)" --> COL
    SEG -- "sem_seg_YOLO_cam_{i}" --> LID
    SCAN --> LID
    COL -- "colored_image_sem_cam_{i}<br/>(Image)" --> OUT1([Imagen coloreada])
    LID -- "colored_lidar_{i}<br/>(PointCloud2)" --> OUT2([Nube coloreada])
```

## Estructura del repositorio

Todos los paquetes viven en `src/`:

| Paquete | Tipo | Descripción |
|---|---|---|
| `data_msgs` | `ament_cmake` | Mensajes propios compartidos por todo el sistema. |
| `data_package` | `ament_python` | Nodo `pubsub`: convierte la imagen de ROS a un buffer de bytes y corrige la distorsión *fisheye* con los parámetros de calibración de `distorsion_yaml/cam{i}.yaml`. |
| `segmentation_package` | `ament_python` | Nodos YOLO de segmentación: `yolo_semantic` (semántica, usado en el pipeline) y `yolo_instance` (instancias). Incluye los pesos `.pt`. |
| `own_coloring` | `ament_python` | Nodos que pintan la imagen a partir de la máscara: `coloring_semantic. Sincroniza imagen y máscara mediante un buffer por *timestamp*. |
| `lidar` | `ament_python` | Nodo `lidar_color`: proyecta la nube del LiDAR sobre la cámara, asigna a cada punto la clase de la máscara y acumula la nube coloreada. Incluye `sensor.yaml` (calibración) y `gt-tum.txt` (trayectoria de referencia en formato TUM). |
| `project_launch` | `ament_python` | Launch file del pipeline completo y configuración por cámara. |
| `raw_image_pipeline` | `ament_cmake` | Preprocesado de imágenes RAW (debayer, balance de blancos, etc.). Es código de terceros, ver [Créditos](#créditos-y-licencias). |

### Mensajes (`data_msgs`)

| Mensaje | Campos principales | Uso |
|---|---|---|
| `ImgBytes` | `header`, `data` (uint8[]), `height`, `width`, `channels`, `dtype` | Imagen serializada como bytes. |
| `ImgSemSeg` | `header`, `rows`, `cols`, `dtype`, `mask` (uint8[]) | Máscara de segmentación semántica (una clase por píxel). |
| `ImgSegMask` | `header`, `detections`, `rows`, `cols`, `dtype`, `masks`, `classes` | Máscaras de segmentación por instancia. |

### Tópicos (para la cámara `i`)

| Tópico | Tipo | Publica |
|---|---|---|
| `/raw_image_pipeline/cam{i}/color/image` | `sensor_msgs/Image` | `raw_image_pipeline_ros` |
| `processed_data_cam_{i}` | `data_msgs/ImgBytes` | `data_package` |
| `sem_seg_YOLO_cam_{i}` | `data_msgs/ImgSemSeg` | `segmentation_package` |
| `colored_image_sem_cam_{i}` | `sensor_msgs/Image` | `own_coloring` |
| `colored_lidar_{i}` | `sensor_msgs/PointCloud2` (`x, y, z, r, g, b, label`, frame `odom`) | `lidar` |

Entradas externas que debe proporcionar el rosbag (o el sistema en vivo):

- `/alphasense_driver_ros/cam{i}/debayered/image/compressed`
- `/rko_lio/deskewed_scan`: nube de puntos del LiDAR ya corregida de movimiento.

## Requisitos

- **ROS 2** con `colcon` (el código está generado con Python 3.12, es decir, Ubuntu 24.04 + ROS 2 Jazzy).
- Paquetes de ROS: `cv_bridge`, `image_transport`, `sensor_msgs_py`, `launch_xml`, `ros2launch`.
- Python: `ultralytics`, `numpy`, `opencv-python`, `scipy`, `matplotlib`, `pyyaml`.
- Para compilar `raw_image_pipeline`: OpenCV, Eigen3 y yaml-cpp.
- `xterm`: el launch abre cada nodo en su propia terminal.
- Los pesos de YOLO incluidos en `src/segmentation_package/segmentation_package/`:
  - `yolo26x-sem.pt` (segmentación semántica)
  - `yolo26m-seg.pt` (segmentación por instancias)

# Cómo ejecutar el proyecto

Se usa el mismo flujo Docker que en la asignatura (imagen `robotica_inteligente_grado`).
El `Dockerfile` de esta carpeta es el de la asignatura más una sección 10 con nuestras
dependencias (xterm, torch CPU, ultralytics).

## 1. Preparar el workspace (fuera del contenedor)

```bash
mkdir -p ~/ros2_ws
cd ~/ros2_ws
git clone https://github.com/cmc186/proyecto_ri.git .
```

El launch lee su configuración de `<workspace>/src/project_launch/config`, así que
`project_launch`, `lidar`, etc. deben colgar directamente de `src/`.

## 2. Construir la imagen

Usa `docker/` como contexto para no enviar el repo entero (con el modelo `.pt`) a Docker:

```bash
cd ~/ros2_ws
docker build -t robotica_inteligente_grado:latest -f docker/Dockerfile docker/
```

Permisos del workspace (ejecutar fuera del contenedor):

```bash
docker run --rm -u root -v ~/ros2_ws:/target robotica_inteligente_grado:latest chmod -R 777 /target
```

## 3. Arrancar el contenedor

**Sin GPU NVIDIA** (portátil con gráfica integrada):

```bash
xhost +local:docker
docker run -it --user developer --network host --ipc host --pid host \
  --env DISPLAY=$DISPLAY --env QT_X11_NO_MITSHM=1 \
  --volume /tmp/.X11-unix:/tmp/.X11-unix:rw \
  --volume ~/ros2_ws:/home/developer/ros2_ws:rw \
  --volume /RUTA/AL/BAG:/data:ro \
  --device /dev/dri --name robotica_inteligente_grado robotica_inteligente_grado:latest
```
Cambia `/RUTA/AL/BAG` por la carpeta con el rosbag.

**Con GPU NVIDIA**: añade
```bash
--env NVIDIA_VISIBLE_DEVICES=all \
--env NVIDIA_DRIVER_CAPABILITIES=all\
--env __NV_PRIME_RENDER_OFFLOAD=1\
--env __GLX_VENDOR_LIBRARY_NAME=nvidia\
--env __GL_THREADED_OPTIMIZATIONS=0 --gpus all
````

Nuestro Dockerfile instala torch en versión CPU, así que la GPU solo acelerará la
parte gráfica (RViz), no YOLO.

Reabrir un contenedor existente:
```bash
xhost +local:docker
docker start robotica_inteligente_grado
docker exec -it --user developer robotica_inteligente_grado bash
```
Borrarlo: `docker rm -f robotica_inteligente_grado`.

## 4. Compilar (dentro del contenedor, solo la primera vez)

```bash
cd ~/ros2_ws
rosdep install --from-paths src --ignore-src -r -y
colcon build
source install/setup.bash
```

## 5. Ejecutar

Terminal 1, pipeline completo (cámaras 0 y 2). Hay que lanzarlo **desde la carpeta
del modelo**, porque los nodos cargan `yolo26x-sem.pt` por ruta relativa:
```bash
cd ~/ros2_ws/src/segmentation_package/segmentation_package
ros2 launch project_launch pipeline.launch.py
```

Terminal 2, los datos (abrir con `docker exec -it --user developer robotica_inteligente_grado bash`):
```bash
ros2 bag play /data/<nombre_del_bag> --clock
```

Terminal 3, visualización:
```bash
ros2 launch rko_lio odometry.launch.py \
  config_file:=RUTA A CONFIG FILE DEL DS\
  initialization_phase:=false \
  publish_deskewed_scan:=true \
  use_sim_time:=true \
  rviz:=true
```
Salidas (cámara 0; sustituir por 2 para la otra):
- Imagen segmentada: display **Image**, tópico `colored_image_sem_cam_0`
- Nube semántica: display **PointCloud2**, tópico `colored_lidar_0`, *Fixed Frame* = `odom`

## Notas
- En CPU, `yolo26x-sem` es lento: las máscaras irán muy por debajo de la tasa de cámara.
- El launch abre cada nodo en una ventana `xterm`, por eso hace falta X11 (`xhost` y `DISPLAY`).
- Si RViz muestra la imagen en gris, pon *Reliability Policy* en `Best Effort`.
- Con `--network host`, si hay varios PC en la misma red conviene fijar `ROS_DOMAIN_ID`
  distinto para no mezclar tópicos (`export ROS_DOMAIN_ID=<número>`).


## Instalación

Desde la **raíz del repositorio** (la carpeta que contiene `src/`):

```bash
# Compilar todo
colcon build

# O solo un paquete concreto
colcon build --packages-select <nombre_paquete>

# Cargar el entorno
source install/setup.bash
```

> `raw_image_pipeline_python` está marcado con `COLCON_IGNORE`, por lo que `colcon` no lo compila.

## Ejecución

1. Lanza el pipeline completo (cámaras 0 y 2):

   ```bash
   ros2 launch project_launch pipeline.launch.py
   ```

2. En otra terminal, reproduce el rosbag con los datos del sensor:

   ```bash
   ros2 bag play <ruta_al_rosbag>
   ```

3. Visualiza los resultados en RViz2 o `rqt_image_view`:

   - Imagen coloreada: `colored_image_sem_cam_0`, `colored_image_sem_cam_2`
   - Nube de puntos coloreada: `colored_lidar_0`, `colored_lidar_2`

Para ejecutar un nodo por separado:

```bash
ros2 run data_package pubsub --ros-args -p camera:=0
ros2 run segmentation_package yolo_semantic --ros-args -p camera:=0
ros2 run own_coloring coloring_semantic --ros-args -p camera:=0
ros2 run lidar lidar_color --ros-args -p camera:=0
```

## Configuración

Los parámetros de cada cámara están en `src/project_launch/config/`:

| Carpeta | Contenido |
|---|---|
| `preprocessing/` | Módulos de `raw_image_pipeline` activos por cámara (actualmente solo balance de blancos `grey_world`), tópico de entrada y prefijo de salida. |
| `data/`, `segmentation/`, `coloring/`, `lidar/` | Parámetro `camera` de cada nodo. |

Para cambiar las cámaras que se lanzan, edita `CAMERA_IDS` en `src/project_launch/launch/pipeline.launch.py`.

La calibración (intrínsecos, distorsión y extrínsecos cámara-LiDAR) está en:

- `src/data_package/data_package/distorsion_yaml/cam{i}.yaml`: corrección *fisheye*.
- `src/lidar/lidar/sensor.yaml`: calibración de las cámaras y transformación base-LiDAR.

## Notas de uso

- El launch resuelve la configuración desde `<workspace>/src/project_launch/config`, así que debe ejecutarse desde un workspace que conserve la carpeta `src/`.
- Los pesos de YOLO se cargan por nombre relativo (`YOLO("yolo26x-sem.pt")`). Si los nodos no los encuentran, ejecútalos desde el directorio donde están los pesos o indica la ruta completa en el código.
- `lidar_color` necesita la trayectoria de referencia `gt-tum.txt` y la odometría/deskew publicada en `/rko_lio/deskewed_scan`.
- Cada nodo se abre en una ventana `xterm`; el nodo `pubsub` usa `-hold` para que la ventana no se cierre al terminar.

## Autoría

Patricia  Pérez Ferre, Hugo Urbán Martínez, Gabriel Niculescu Ruso y Carlos Molera Canals,  Universidad de Alicante.

## Créditos y licencias

El código propio se distribuye bajo licencia [MIT](LICENSE).

El directorio `src/raw_image_pipeline` es código de terceros con su propia licencia:

- [`raw_image_pipeline`](src/raw_image_pipeline), de Matias Mattamala y colaboradores (ETH Zurich / Oxford), bajo licencia MIT.
- `raw_image_pipeline_white_balance` se basa en [AutoWhiteBalance](https://github.com/yuanxy92/AutoWhiteBalance) de Shane Yuan, bajo licencia GNU.
- `raw_image_pipeline_python` utiliza [cvnp](https://github.com/pthom/cvnp) de Pascal Thomet, bajo licencia MIT.
- La segmentación se apoya en [Ultralytics YOLO](https://github.com/ultralytics/ultralytics).
