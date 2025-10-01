"""
En este modulo se llevara acabo el control de todos los módulos del funcionamiento de
este programa, incluyendo la ejecución final del grafico.
"""
import pygame
import os
from gl import *

# Configuración HD 720p - Excelente calidad sin pantalla completa
width = 1280  # HD 720p width
height = 720  # HD 720p height

pygame.init()
screen = pygame.display.set_mode((width, height), pygame.SCALED)
clock = pygame.time.Clock()
rend = Renderer(screen)

# ESCENA DE ALTA RESOLUCIÓN
rend.create_combined_scene()

# Configurar cámara
rend.set_camera((0, 0, 2.5))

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
    print("Usando fondo oscuro")

print("\n" + "="*75)
print("🎨 RAY TRACER HD 720p - ALTA CALIDAD")
print("="*75)
print("RESOLUCIÓN PREMIUM:")
print("  ✅ HD 720p: 1280x720 píxeles NATIVOS")
print("  ✅ Sin pixelado - Excelente calidad")
print("  ✅ Detalles nítidos y claros")
print("  ✅ 921,600 píxeles totales")
print("  ✅ Ventana optimizada (no pantalla completa)")
print("")
print("Figuras con colores oscuros:")
print("  🔴 Rojo oscuro    🔵 Azul oscuro    🟢 Verde oscuro")
print("  🟣 Púrpura        🟡 Dorado         🟠 Naranja")
print("\n⏱️  TIEMPO ESTIMADO: 10-15 minutos")
print("    (Excelente balance calidad/tiempo)")
print("\nControles:")
print("  ESC: Salir  |  ENTER: Guardar  |  R: Re-renderizar")
print("="*75)
print("\n⏳ Iniciando renderizado HD 720p...")
print("   (Tiempo razonable con excelente calidad ☕)")
print()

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
                filename = "escena_HD720p_1280x720.bmp"
                rend.save_bmp(filename)
            elif e.key == pygame.K_r:
                rend.reset_render()
                start_time = pygame.time.get_ticks()
                print("\n🔄 Re-renderizando en HD 720p...")

    rend.glClear()
    rend.glRender()

    if rend.raytracing_completed:
        elapsed_time = (pygame.time.get_ticks() - start_time) / 1000.0
        minutes = int(elapsed_time // 60)
        seconds = elapsed_time % 60
        if minutes > 0:
            time_str = f"{minutes}m {seconds:.1f}s"
        else:
            time_str = f"{seconds:.1f}s"
        title = f"✨ HD 720p Completado en {time_str} | ENTER: Guardar | ESC: Salir"
    else:
        progress = (rend.current_line / rend.render_height) * 100
        elapsed_time = (pygame.time.get_ticks() - start_time) / 1000.0
        
        if progress > 3:
            estimated_total = (elapsed_time / progress) * 100
            remaining = max(0, estimated_total - elapsed_time)
            remaining_min = int(remaining // 60)
            remaining_sec = int(remaining % 60)
            time_str = f"~{remaining_min}m {remaining_sec}s"
        else:
            time_str = "Calculando..."
        
        title = f"🎨 {progress:.1f}% | {time_str} | HD 720p 1280x720 | ESC: Salir"
    
    pygame.display.set_caption(title)
    pygame.display.flip()
    clock.tick(60)

pygame.quit()