# proyecto_ri
Repositorio destinado a la estructuración del proyecto final de la asignatura Robótica Inteligente del Grado en Ingeniería en Inteligencia Artificial

En principio, y de cara a que sea manejable por todos, en este repositorio se incluirán únicamente los paquetes de los distintos componentes que vayamos elaborando. De querer construirlos, simplemente sería necesario situarse en la raíz /src y ejecutar colcon build --packages-select <<package_name>> o simplemente colcon build. 



Paquetes elaborados hasta el momento 

1) data_package: conversión buffer-imagen
2) data_msgs: mensajes a usar por todo el sistema
3) own coloring: toma segmentación e imagen, la pinta y muestra
4) segmentation_package: nodo de yolo que segmenta la imagen
5) lidar: pinta la nube del LiDAR

## Instrucciones

Para ejecutar la demostración, solo hace falta usar el siguiente comando:

```bash
ros2 launch project_launch pipeline.launch.py
```
