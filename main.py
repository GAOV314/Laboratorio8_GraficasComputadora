"""
En este modulo se llevara acabo el control de todos los módulos del funcionamiento de
este programa, incluyendo la ejecución final del grafico.
"""
import pygame
import os
from gl import *

# Configuración de alta calidad
width = 800
height = 600
pygame.init()
screen = pygame.display.set_mode((width, height), pygame.SCALED)
clock = pygame.time.Clock()
rend = Renderer(screen)

# ====== CAMBIAR AQUÍ PARA ELEGIR LA ESCENA ======
# Opción 1: Escena original con cubos, disco y triángulo
# rend.create_room_scene()

# Opción 2: NUEVA ESCENA con toroides (opaco, reflectivo, transparente)
rend.create_torus_scene()
# ================================================

# Configurar cámara
rend.set_camera((0, 0, 3))

# Intentar cargar environment maps
environment_files = [
    "environment.hdr",
    "skybox.hdr", 
    "hdri.hdr",
    "environment.jpg",
    "skybox.jpg",
    "environment.png",
    "skybox.png"
]

environment_loaded = False
for env_file in environment_files:
    if os.path.exists(env_file):
        print(f"Intentando cargar: {env_file}")
        if rend.load_environment_map(env_file):
            environment_loaded = True
            break

if not environment_loaded:
    print("No se encontró environment map - usando fondo por defecto")

print("\n=== RAY TRACER - ESCENA CON TOROIDES ===")
print("3 Toroides con diferentes materiales:")
print("  • Opaco (rojo mate)")
print("  • Reflectivo (dorado metálico)")
print("  • Transparente (vidrio azul)")
print("\nControles:")
print("- ESC: Salir")
print("- ENTER: Guardar imagen")
print("- R: Re-renderizar")
print("- ESPACIO: Información de archivos")
print("\nRenderizando toroides...")
print("Nota: Los toroides son complejos, el renderizado puede tardar un poco más.")

running = True
start_time = pygame.time.get_ticks()

while running:
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            running = False
        elif e.type == pygame.KEYDOWN:
            if e.key == pygame.K_ESCAPE:
                running = False
            elif e.key == pygame.K_RETURN:
                filename = "torus_scene.bmp"
                rend.save_bmp(filename)
                print(f"Imagen guardada como {filename}")
            elif e.key == pygame.K_r:
                rend.reset_render()
                start_time = pygame.time.get_ticks()
                print("Re-renderizando...")
            elif e.key == pygame.K_SPACE:
                print("\n=== Archivos en directorio actual ===")
                files = os.listdir(".")
                image_files = [f for f in files if f.lower().endswith(('.hdr', '.jpg', '.jpeg', '.png', '.bmp'))]
                if image_files:
                    print("Archivos de imagen encontrados:")
                    for f in image_files:
                        size = os.path.getsize(f)
                        print(f"  - {f} ({size} bytes)")
                else:
                    print("No se encontraron archivos de imagen.")
                print("=======================================\n")

    rend.glClear()
    rend.glRender()

    # Mostrar progreso y tiempo
    if rend.raytracing_completed:
        elapsed_time = (pygame.time.get_ticks() - start_time) / 1000.0
        env_status = "Con Environment Map" if rend.environment_map else "Sin Environment Map"
        title = f"Toroides {env_status} | Completado en {elapsed_time:.1f}s | ESC: Salir | ENTER: Guardar"
    else:
        progress = (rend.current_line / rend.render_height) * 100
        elapsed_time = (pygame.time.get_ticks() - start_time) / 1000.0
        title = f"Renderizando Toroides... {progress:.1f}% | {elapsed_time:.1f}s | ESC: Salir"
    
    pygame.display.set_caption(title)
    pygame.display.flip()
    clock.tick(60)

pygame.quit()