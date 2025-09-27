"""
En esta clase se realizaran todo lo que este relacionado con mostrar 
cosas en pantalla y efectos, como los reflejos entre otros.
"""
import pygame
import math
import struct
import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from objects.object import Material, Light
from objects.plane import Plane
from objects.disk import Disk
from objects.triangle import Triangle
from objects.cube import Cube
from objects.torus import Torus
from mathe import *

RAYTRACER = 3 

class SimpleEnvironmentMap:
    """Environment map más simple que funciona con archivos de imagen comunes"""
    def __init__(self, filename):
        self.width = 0
        self.height = 0
        self.pixels = []
        self.load_image(filename)
    
    def load_image(self, filename):
        """Carga una imagen usando pygame (soporta JPG, PNG, etc.)"""
        try:
            surface = pygame.image.load(filename)
            self.width = surface.get_width()
            self.height = surface.get_height()
            
            print(f"Cargando imagen: {filename} ({self.width}x{self.height})")
            
            self.pixels = []
            for y in range(self.height):
                row = []
                for x in range(self.width):
                    color = surface.get_at((x, y))
                    normalized_color = [color.r / 255.0, color.g / 255.0, color.b / 255.0]
                    row.append(normalized_color)
                self.pixels.append(row)
            
            return True
        except Exception as e:
            print(f"Error cargando imagen {filename}: {e}")
            return False
    
    def sample(self, direction):
        """Muestrea el environment map basado en la dirección del rayo"""
        if not self.pixels:
            return [0.2, 0.2, 0.3]
        
        u = 0.5 + math.atan2(direction[2], direction[0]) / (2 * math.pi)
        v = 0.5 - math.asin(max(-1, min(1, direction[1]))) / math.pi
        
        x = int(u * self.width) % self.width
        y = int(v * self.height) % self.height
        
        return self.pixels[y][x]

class Renderer:
    def __init__(self, screen):
        self.screen = screen
        self.width = screen.get_width()
        self.height = screen.get_height()
        
        # RESOLUCIÓN MEJORADA
        self.render_scale = 2  
        self.render_width = self.width // self.render_scale
        self.render_height = self.height // self.render_scale
        
        # Configuración de renderizado
        self.background_color = [0.2, 0.2, 0.3]
        self.objects = []
        self.lights = []
        self.camera_position = [0, 0, 0]
        self.environment_map = None
        self.raytracing_completed = False
        self.rendered_surface = None
        
        # Configuración de la cámara
        self.fov = 60
        self.aspect_ratio = self.width / self.height
        
        # Para mostrar progreso
        self.current_line = 0
        
        print(f"Renderer inicializado: {self.width}x{self.height} -> {self.render_width}x{self.render_height}")
        
    def set_camera(self, position):
        self.camera_position = position
        
    def add_object(self, obj):
        self.objects.append(obj)
        
    def add_light(self, light):
        self.lights.append(light)
        
    def load_environment_map(self, filename):
        """Carga un environment map"""
        try:
            self.environment_map = SimpleEnvironmentMap(filename)
            return True
        except Exception as e:
            print(f"Error cargando environment map: {e}")
            return False
    
    def create_room_scene(self):
        """Crea la escena de la habitación según las especificaciones EXACTAS"""
        self.objects.clear()
        self.lights.clear()
        
        # Materiales mejorados para mejor calidad visual
        white_wall = Material(
            diffuse=(0.95, 0.95, 0.95),
            specular=(0.2, 0.2, 0.2),
            ambient=(0.3, 0.3, 0.3),
            shininess=20,
            reflectivity=0.1
        )
        
        glass_floor = Material(
            diffuse=(0.7, 0.8, 0.9),
            specular=(0.5, 0.5, 0.5),
            ambient=(0.2, 0.25, 0.3),
            shininess=50,
            reflectivity=0.3,
            transparency=0.1
        )
        
        purple_rock = Material(
            diffuse=(0.6, 0.2, 0.8),
            specular=(0.15, 0.1, 0.2),
            ambient=(0.2, 0.1, 0.25),
            shininess=10,
            reflectivity=0.05
        )
        
        yellow_material = Material(
            diffuse=(0.9, 0.8, 0.1),
            specular=(0.3, 0.25, 0.1),
            ambient=(0.25, 0.2, 0.05),
            shininess=25,
            reflectivity=0.15
        )
        
        lava_material = Material(
            diffuse=(0.9, 0.1, 0.1),
            specular=(0.4, 0.2, 0.2),
            ambient=(0.4, 0.15, 0.15),
            shininess=40,
            reflectivity=0.2,
            transparency=0.1
        )
        
        # === HABITACIÓN: 5 PLANOS ===
        floor = Plane([0, -3, 0], [0, 1, 0], glass_floor)
        self.add_object(floor)
        
        ceiling = Plane([0, 3, 0], [0, -1, 0], white_wall)
        self.add_object(ceiling)
        
        back_wall = Plane([0, 0, -8], [0, 0, 1], white_wall)
        self.add_object(back_wall)
        
        left_wall = Plane([-4, 0, 0], [1, 0, 0], white_wall)
        self.add_object(left_wall)
        
        right_wall = Plane([4, 0, 0], [-1, 0, 0], white_wall)
        self.add_object(right_wall)
        
        # === DOS CUBOS EN EL SUELO (SEPARADOS) ===
        cube1 = Cube([-2.5, -3, -6], [-1.5, -2, -5], purple_rock)
        self.add_object(cube1)
        
        cube2 = Cube([1.5, -3, -6.5], [2.5, -2, -5.5], yellow_material)
        self.add_object(cube2)
        
        # === DISCO EN LA PARED DEL FONDO (ARRIBA, CENTRADO) ===
        disk = Disk([0, 1.8, -7.99], [0, 0, 1], 0.6, lava_material)
        self.add_object(disk)
        
        # === TRIÁNGULO DEBAJO DEL DISCO ===
        triangle = Triangle(
            [-0.5, 0.5, -7.99],
            [0.5, 0.5, -7.99],
            [0, -0.2, -7.99],
            lava_material
        )
        self.add_object(triangle)
        
        # === ILUMINACIÓN (SPOT LIGHTS) ===
        light1 = Light([-3, 2.5, -7.5], (1.0, 1.0, 1.0), 1.4)
        light2 = Light([3, 2.5, -7.5], (1.0, 1.0, 1.0), 1.4)
        ambient_light = Light([0, 0, 0], (0.3, 0.3, 0.3), 0.4)
        front_light = Light([0, 1, -2], (0.8, 0.8, 0.8), 0.8)
        
        self.add_light(light1)
        self.add_light(light2)
        self.add_light(ambient_light)
        self.add_light(front_light)
        
        print("=== ESCENA CREADA: HABITACIÓN CON CUBOS, DISCO Y TRIÁNGULO ===")
        print(f"- {len([obj for obj in self.objects if isinstance(obj, Plane)])} planos")
        print(f"- {len([obj for obj in self.objects if isinstance(obj, Cube)])} cubos")
        print(f"- 1 disco + 1 triángulo")
        print(f"- {len(self.lights)} luces")
        print(f"Resolución: {self.render_width}x{self.render_height}")
        print("============================================================")
    
    def create_torus_scene(self):
        """NUEVA ESCENA: Habitación con 3 toroides MEJORADOS"""
        self.objects.clear()
        self.lights.clear()
        
        # === MATERIALES PARA TOROIDES (MEJORADOS) ===
        
        # Material OPACO (rojo mate intenso)
        opaque_material = Material(
            diffuse=(0.9, 0.15, 0.15),
            specular=(0.15, 0.05, 0.05),
            ambient=(0.25, 0.05, 0.05),
            shininess=15,
            reflectivity=0.0,
            transparency=0.0
        )
        
        # Material REFLECTIVO (oro metálico brillante)
        reflective_material = Material(
            diffuse=(0.75, 0.55, 0.15),
            specular=(1.0, 0.95, 0.6),
            ambient=(0.2, 0.15, 0.05),
            shininess=120,
            reflectivity=0.85,
            transparency=0.0
        )
        
        # Material TRANSPARENTE (cristal azul claro)
        transparent_material = Material(
            diffuse=(0.15, 0.35, 0.75),
            specular=(0.95, 0.95, 0.95),
            ambient=(0.05, 0.1, 0.2),
            shininess=150,
            reflectivity=0.15,
            transparency=0.90,
            refractive_index=1.5
        )
        
        # Material para las paredes
        white_wall = Material(
            diffuse=(0.95, 0.95, 0.95),
            specular=(0.2, 0.2, 0.2),
            ambient=(0.35, 0.35, 0.35),
            shininess=20,
            reflectivity=0.12
        )
        
        # Material para el suelo (más reflectivo)
        reflective_floor = Material(
            diffuse=(0.5, 0.5, 0.6),
            specular=(0.8, 0.8, 0.8),
            ambient=(0.2, 0.2, 0.25),
            shininess=80,
            reflectivity=0.5
        )
        
        # === HABITACIÓN: 5 PLANOS (conservados) ===
        floor = Plane([0, -2, 0], [0, 1, 0], reflective_floor)
        self.add_object(floor)
        
        ceiling = Plane([0, 3.5, 0], [0, -1, 0], white_wall)
        self.add_object(ceiling)
        
        back_wall = Plane([0, 0, -8], [0, 0, 1], white_wall)
        self.add_object(back_wall)
        
        left_wall = Plane([-5, 0, 0], [1, 0, 0], white_wall)
        self.add_object(left_wall)
        
        right_wall = Plane([5, 0, 0], [-1, 0, 0], white_wall)
        self.add_object(right_wall)
        
        # === 3 TOROIDES MEJORADOS CON MEJOR POSICIONAMIENTO ===
        
        # TOROIDE 1: OPACO (rojo) - Izquierda, tamaño grande
        torus1 = Torus(
            center=[-2.2, 0.3, -5],
            major_radius=0.7,
            minor_radius=0.25,
            material=opaque_material
        )
        self.add_object(torus1)
        print("✓ Toroide OPACO creado (rojo mate)")
        
        # TOROIDE 2: REFLECTIVO (dorado) - Centro, tamaño mediano, elevado
        torus2 = Torus(
            center=[0, 0.8, -4.5],
            major_radius=0.6,
            minor_radius=0.22,
            material=reflective_material
        )
        self.add_object(torus2)
        print("✓ Toroide REFLECTIVO creado (oro metálico)")
        
        # TOROIDE 3: TRANSPARENTE (cristal azul) - Derecha, tamaño pequeño
        torus3 = Torus(
            center=[2.3, -0.2, -5.2],
            major_radius=0.55,
            minor_radius=0.18,
            material=transparent_material
        )
        self.add_object(torus3)
        print("✓ Toroide TRANSPARENTE creado (cristal azul)")
        
        # === ILUMINACIÓN MEJORADA (SPOT LIGHTS) ===
        # Luces principales en las esquinas superiores traseras
        light1 = Light([-3.5, 3, -7], (1.0, 0.95, 0.85), 1.8)
        light2 = Light([3.5, 3, -7], (0.85, 0.95, 1.0), 1.8)
        
        # Luz frontal superior para iluminar bien los toroides
        front_light = Light([0, 2.5, -1], (1.0, 1.0, 1.0), 1.3)
        
        # Luz lateral para dar profundidad
        side_light = Light([-4, 1, -3], (0.9, 0.9, 0.95), 0.9)
        
        # Luz ambiental
        ambient_light = Light([0, 0, 0], (0.45, 0.45, 0.5), 0.5)
        
        self.add_light(light1)
        self.add_light(light2)
        self.add_light(front_light)
        self.add_light(side_light)
        self.add_light(ambient_light)
        
        print("\n" + "="*70)
        print("=== ESCENA MEJORADA: HABITACIÓN CON TOROIDES ===")
        print("="*70)
        print(f"✓ {len([obj for obj in self.objects if isinstance(obj, Plane)])} planos (habitación)")
        print(f"✓ {len([obj for obj in self.objects if isinstance(obj, Torus)])} toroides:")
        print("  1. Toroide OPACO (rojo mate intenso) - Izquierda, grande")
        print("  2. Toroide REFLECTIVO (oro metálico brillante) - Centro, mediano")
        print("  3. Toroide TRANSPARENTE (cristal azul) - Derecha, pequeño")
        print(f"✓ {len(self.lights)} luces spot mejoradas")
        print(f"✓ Resolución: {self.render_width}x{self.render_height} → {self.width}x{self.height}")
        print("="*70 + "\n")
    
    def cast_ray(self, ray_origin, ray_direction, recursion_depth=0):
        """Ray casting optimizado con mejor calidad"""
        if recursion_depth > 4:  # Aumentado para toroides transparentes
            return [0, 0, 0]
        
        # Encontrar la intersección más cercana
        closest_t = float('inf')
        closest_object = None
        
        for obj in self.objects:
            t = obj.ray_intersect(ray_origin, ray_direction)
            if t is not None and t > 0.001 and t < closest_t:
                closest_t = t
                closest_object = obj
        
        if closest_object is None:
            if self.environment_map:
                return self.environment_map.sample(ray_direction)
            return self.background_color
        
        # Calcular punto de intersección y normal
        intersection_point = [ray_origin[i] + closest_t * ray_direction[i] for i in range(3)]
        normal = closest_object.get_normal(intersection_point)
        
        # Calcular color con iluminación mejorada
        color = self.calculate_lighting_improved(intersection_point, normal, ray_direction, closest_object.material)
        
        # Reflexiones mejoradas
        if closest_object.material.reflectivity > 0.05 and recursion_depth < 4:
            reflected_dir = reflect_vector(ray_direction, normal)
            reflected_origin = vector_add(intersection_point, vector_multiply(normal, 0.001))
            reflected_color = self.cast_ray(reflected_origin, reflected_dir, recursion_depth + 1)
            
            for i in range(3):
                color[i] = lerp(color[i], reflected_color[i], closest_object.material.reflectivity)
        
        # Transparencia/refracción mejorada
        if closest_object.material.transparency > 0.05 and recursion_depth < 4:
            refracted_dir = refract_vector(ray_direction, normal, closest_object.material.refractive_index)
            if refracted_dir:
                refracted_origin = vector_subtract(intersection_point, vector_multiply(normal, 0.001))
                refracted_color = self.cast_ray(refracted_origin, refracted_dir, recursion_depth + 1)
                
                for i in range(3):
                    color[i] = lerp(color[i], refracted_color[i], closest_object.material.transparency)
        
        return color
    
    def calculate_lighting_improved(self, point, normal, view_direction, material):
        """Cálculo de iluminación mejorado para mejor calidad visual"""
        color = [0, 0, 0]
        
        # Calcular todas las luces para mejor calidad
        for light in self.lights:
            if light.intensity <= 0:
                continue
                
            light_direction = vector_normalize(vector_subtract(light.position, point))
            distance_to_light = vector_magnitude(vector_subtract(light.position, point))
            
            # Atenuación por distancia (solo para luces puntuales)
            if distance_to_light > 0.1:
                attenuation = 1.0 / (1.0 + 0.05 * distance_to_light + 0.005 * distance_to_light * distance_to_light)
            else:
                attenuation = 1.0
            
            # Verificar sombras con mayor precisión
            in_shadow = self.is_in_shadow_precise(point, light_direction, light.position)
            shadow_factor = 0.25 if in_shadow else 1.0
            
            # Componente difusa (Lambert)
            diffuse_intensity = max(0, dot_product(normal, light_direction))
            
            # Componente especular (Phong)
            reflected_light = reflect_vector(vector_multiply(light_direction, -1), normal)
            view_dir_normalized = vector_normalize(vector_multiply(view_direction, -1))
            specular_intensity = max(0, dot_product(reflected_light, view_dir_normalized))
            specular_intensity = specular_intensity ** material.shininess
            
            # Combinar componentes con atenuación y sombras
            effective_intensity = light.intensity * attenuation * shadow_factor
            
            for i in range(3):
                diffuse = material.diffuse[i] * light.color[i] * diffuse_intensity * effective_intensity
                specular = material.specular[i] * light.color[i] * specular_intensity * effective_intensity
                color[i] += diffuse + specular
        
        # Agregar componente ambiental
        for i in range(3):
            color[i] += material.ambient[i]
            color[i] = clamp(color[i])
        
        return color
    
    def is_in_shadow_precise(self, point, light_direction, light_position):
        """Detección de sombras más precisa"""
        distance_to_light = vector_magnitude(vector_subtract(light_position, point))
        shadow_ray_origin = vector_add(point, vector_multiply(light_direction, 0.001))
        
        for obj in self.objects:
            t = obj.ray_intersect(shadow_ray_origin, light_direction)
            if t is not None and 0.001 < t < distance_to_light:
                return True
        return False
    
    def get_ray_direction(self, x, y):
        """Calcula la dirección del rayo para un píxel dado"""
        px = (2 * x / self.render_width) - 1
        py = 1 - (2 * y / self.render_height)
        
        px *= self.aspect_ratio * math.tan(math.radians(self.fov / 2))
        py *= math.tan(math.radians(self.fov / 2))
        
        direction = vector_normalize([px, py, -1])
        return direction
    
    def glClear(self):
        """Limpia la pantalla"""
        self.screen.fill((0, 0, 0))
    
    def glRender(self):
        """Renderiza la escena usando ray tracing optimizado"""
        if self.raytracing_completed:
            if self.rendered_surface:
                scaled_surface = pygame.transform.smoothscale(self.rendered_surface, (self.width, self.height))
                self.screen.blit(scaled_surface, (0, 0))
            return
        
        if self.rendered_surface is None:
            self.rendered_surface = pygame.Surface((self.render_width, self.render_height))
        
        lines_per_frame = 4  # Balance entre velocidad y calidad
        
        for line_offset in range(lines_per_frame):
            if self.current_line >= self.render_height:
                self.raytracing_completed = True
                print("\n✓ ¡Renderizado completado!")
                break
            
            y = self.current_line
            
            for x in range(self.render_width):
                ray_direction = self.get_ray_direction(x, y)
                color = self.cast_ray(self.camera_position, ray_direction)
                
                # Gamma correction para mejor visualización
                gamma_corrected = [pow(clamp(color[i]), 1.0/2.2) for i in range(3)]
                pygame_color = [int(gamma_corrected[i] * 255) for i in range(3)]
                
                self.rendered_surface.set_at((x, y), pygame_color)
            
            self.current_line += 1
        
        # Mostrar progreso escalado
        if self.rendered_surface:
            current_height = min(self.current_line, self.render_height)
            if current_height > 0:
                current_surface = self.rendered_surface.subsurface((0, 0, self.render_width, current_height))
                scaled_height = int(self.height * current_height / self.render_height)
                scaled_surface = pygame.transform.smoothscale(current_surface, (self.width, scaled_height))
                self.screen.blit(scaled_surface, (0, 0))
    
    def save_bmp(self, filename):
        """Guarda la imagen renderizada como BMP de alta calidad"""
        if self.rendered_surface and self.raytracing_completed:
            scaled_surface = pygame.transform.smoothscale(self.rendered_surface, (self.width, self.height))
            pygame.image.save(scaled_surface, filename)
            print(f"✓ Imagen guardada como {filename}")
        else:
            pygame.image.save(self.screen, filename)
            print(f"✓ Imagen parcial guardada como {filename}")
    
    def reset_render(self):
        """Reinicia el renderizado"""
        self.raytracing_completed = False
        self.rendered_surface = None
        self.current_line = 0