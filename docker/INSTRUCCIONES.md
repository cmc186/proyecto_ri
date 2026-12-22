# Cómo ejecutar el proyecto

Se usa el mismo flujo Docker que en la asignatura (imagen `robotica_inteligente_grado`).
El `Dockerfile` de esta carpeta es el del profesor más una sección 10 con nuestras
dependencias (xterm, torch CPU, ultralytics).

## 1. Preparar el workspace (fuera del contenedor)

```bash
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src
git clone https://github.com/cmc186/proyecto_ri.git .   # el contenido del repo debe quedar directamente en src/
```

El launch lee su configuración de `<workspace>/src/project_launch/config`, así que
`project_launch`, `lidar`, etc. deben colgar directamente de `src/`.

## 2. Construir la imagen

Usa `docker/` como contexto para no enviar el repo entero (con el modelo `.pt`) a Docker:

```bash
cd ~/ros2_ws/src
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
> Cambia `/RUTA/AL/BAG` por la carpeta con el rosbag.

**Con GPU NVIDIA** (comando original del profesor): añade
`--env NVIDIA_VISIBLE_DEVICES=all --env NVIDIA_DRIVER_CAPABILITIES=all --env __NV_PRIME_RENDER_OFFLOAD=1 --env __GLX_VENDOR_LIBRARY_NAME=nvidia --env __GL_THREADED_OPTIMIZATIONS=0 --gpus all`.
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
rviz2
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
