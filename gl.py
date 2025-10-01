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
from objects.ellipsoid import Ellipsoid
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
        
        # ===== HD 720p - RESOLUCIÓN NATIVA =====
        self.render_scale = 1.0  # RESOLUCIÓN 100% NATIVA
        self.render_width = int(self.width / self.render_scale)
        self.render_height = int(self.height / self.render_scale)
        
        # Configuración de renderizado
        self.background_color = [0.08, 0.08, 0.10]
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
        
        # Sin antialiasing
        self.use_antialiasing = False
        
        total_pixels = self.render_width * self.render_height
        megapixels = total_pixels / 1_000_000
        
        print(f"🎨 Renderer HD 720p - ALTA CALIDAD:")
        print(f"   Resolución: {self.render_width}x{self.render_height} (NATIVA)")
        print(f"   Total píxeles: {total_pixels:,} ({megapixels:.2f} MP)")
        print(f"   Calidad: Excelente - Sin pixelado")
        print(f"   Tiempo estimado: 10-15 minutos")
        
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
    
    def create_combined_scene(self):
        """ESCENA OPTIMIZADA para HD 720p"""
        self.objects.clear()
        self.lights.clear()
        
        # === MATERIALES ===
        
        # TOROIDES
        torus_opaque = Material(
            diffuse=(0.7, 0.0, 0.0),
            specular=(0.1, 0.0, 0.0),
            ambient=(0.15, 0.0, 0.0),
            shininess=15,
            reflectivity=0.0,
            transparency=0.0
        )
        
        torus_reflective = Material(
            diffuse=(0.1, 0.2, 0.6),
            specular=(0.4, 0.5, 0.8),
            ambient=(0.05, 0.08, 0.2),
            shininess=100,
            reflectivity=0.8,
            transparency=0.0
        )
        
        torus_transparent = Material(
            diffuse=(0.0, 0.5, 0.2),
            specular=(0.5, 0.8, 0.5),
            ambient=(0.0, 0.15, 0.08),
            shininess=120,
            reflectivity=0.2,
            transparency=0.85,
            refractive_index=1.5
        )
        
        # ELIPSOIDES
        ellipsoid_opaque = Material(
            diffuse=(0.5, 0.0, 0.5),
            specular=(0.1, 0.0, 0.1),
            ambient=(0.15, 0.0, 0.15),
            shininess=20,
            reflectivity=0.0,
            transparency=0.0
        )
        
        ellipsoid_reflective = Material(
            diffuse=(0.6, 0.5, 0.0),
            specular=(0.8, 0.7, 0.3),
            ambient=(0.18, 0.15, 0.0),
            shininess=90,
            reflectivity=0.75,
            transparency=0.0
        )
        
        ellipsoid_transparent = Material(
            diffuse=(0.7, 0.3, 0.0),
            specular=(0.8, 0.5, 0.3),
            ambient=(0.2, 0.1, 0.0),
            shininess=110,
            reflectivity=0.25,
            transparency=0.8,
            refractive_index=1.6
        )
        
        # PLANOS - SIN REFLEXIÓN
        gray_wall_matte = Material(
            diffuse=(0.5, 0.5, 0.5),
            specular=(0.0, 0.0, 0.0),
            ambient=(0.15, 0.15, 0.15),
            shininess=1,
            reflectivity=0.0,
            transparency=0.0
        )
        
        dark_floor_matte = Material(
            diffuse=(0.2, 0.2, 0.22),
            specular=(0.0, 0.0, 0.0),
            ambient=(0.08, 0.08, 0.09),
            shininess=1,
            reflectivity=0.0,
            transparency=0.0
        )
        
        # === HABITACIÓN: 5 PLANOS ===
        floor = Plane([0, -2, 0], [0, 1, 0], dark_floor_matte)
        self.add_object(floor)
        
        ceiling = Plane([0, 3, 0], [0, -1, 0], gray_wall_matte)
        self.add_object(ceiling)
        
        back_wall = Plane([0, 0, -6], [0, 0, 1], gray_wall_matte)
        self.add_object(back_wall)
        
        left_wall = Plane([-4, 0, 0], [1, 0, 0], gray_wall_matte)
        self.add_object(left_wall)
        
        right_wall = Plane([4, 0, 0], [-1, 0, 0], gray_wall_matte)
        self.add_object(right_wall)
        
        # === 3 TOROIDES (FILA SUPERIOR) ===
        print("🍩 Creando Toroides en HD 720p:")
        
        torus1 = Torus(
            center=[-2.2, 0.7, -3.8],
            major_radius=0.55,
            minor_radius=0.20,
            material=torus_opaque
        )
        self.add_object(torus1)
        print("  ✓ Toroide OPACO (🔴 Rojo oscuro)")
        
        torus2 = Torus(
            center=[0, 0.9, -3.5],
            major_radius=0.52,
            minor_radius=0.19,
            material=torus_reflective
        )
        self.add_object(torus2)
        print("  ✓ Toroide REFLECTIVO (🔵 Azul oscuro)")
        
        torus3 = Torus(
            center=[2.2, 0.5, -4.0],
            major_radius=0.54,
            minor_radius=0.18,
            material=torus_transparent
        )
        self.add_object(torus3)
        print("  ✓ Toroide TRANSPARENTE (🟢 Verde oscuro)")
        
        # === 3 ELIPSOIDES (FILA INFERIOR) ===
        print("\n🥚 Creando Elipsoides en HD 720p:")
        
        ellipsoid1 = Ellipsoid(
            center=[-2.3, -0.5, -4.2],
            radii=[0.55, 0.42, 0.48],
            material=ellipsoid_opaque
        )
        self.add_object(ellipsoid1)
        print("  ✓ Elipsoide OPACO (🟣 Púrpura oscuro)")
        
        ellipsoid2 = Ellipsoid(
            center=[0, -0.2, -3.8],
            radii=[0.42, 0.63, 0.42],
            material=ellipsoid_reflective
        )
        self.add_object(ellipsoid2)
        print("  ✓ Elipsoide REFLECTIVO (🟡 Dorado oscuro)")
        
        ellipsoid3 = Ellipsoid(
            center=[2.3, -0.6, -4.4],
            radii=[0.49, 0.49, 0.63],
            material=ellipsoid_transparent
        )
        self.add_object(ellipsoid3)
        print("  ✓ Elipsoide TRANSPARENTE (🟠 Naranja oscuro)")
        
        # === ILUMINACIÓN ===
        main_light = Light([0, 2, 2], (1.0, 1.0, 1.0), 1.2)
        back_light = Light([-3, 2, -5], (0.9, 0.9, 1.0), 0.8)
        ambient_light = Light([0, 0, 0], (0.3, 0.3, 0.32), 0.4)
        
        self.add_light(main_light)
        self.add_light(back_light)
        self.add_light(ambient_light)
        
        print("\n" + "="*75)
        print("🎨 === ESCENA HD 720p - ALTA CALIDAD ===")
        print("="*75)
        print(f"Resolución: {self.render_width}x{self.render_height} (100% NATIVA)")
        print(f"Píxeles totales: {self.render_width * self.render_height:,}")
        print("Calidad: Excelente - Sin pixelado visible")
        print("Tiempo estimado: 10-15 minutos")
        print("="*75 + "\n")
    
    def cast_ray(self, ray_origin, ray_direction, recursion_depth=0):
        """Ray casting OPTIMIZADO"""
        if recursion_depth > 3:
            return [0, 0, 0]
        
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
        
        intersection_point = [ray_origin[i] + closest_t * ray_direction[i] for i in range(3)]
        normal = closest_object.get_normal(intersection_point)
        
        color = self.calculate_lighting_optimized(intersection_point, normal, ray_direction, closest_object.material)
        
        if closest_object.material.reflectivity > 0.1 and recursion_depth < 3:
            reflected_dir = reflect_vector(ray_direction, normal)
            reflected_origin = vector_add(intersection_point, vector_multiply(normal, 0.001))
            reflected_color = self.cast_ray(reflected_origin, reflected_dir, recursion_depth + 1)
            
            for i in range(3):
                color[i] = lerp(color[i], reflected_color[i], closest_object.material.reflectivity)
        
        if closest_object.material.transparency > 0.1 and recursion_depth < 3:
            refracted_dir = refract_vector(ray_direction, normal, closest_object.material.refractive_index)
            if refracted_dir:
                refracted_origin = vector_subtract(intersection_point, vector_multiply(normal, 0.001))
                refracted_color = self.cast_ray(refracted_origin, refracted_dir, recursion_depth + 1)
                
                for i in range(3):
                    color[i] = lerp(color[i], refracted_color[i], closest_object.material.transparency)
        
        return color
    
    def calculate_lighting_optimized(self, point, normal, view_direction, material):
        """Cálculo de iluminación OPTIMIZADO"""
        color = [0, 0, 0]
        
        for light in self.lights:
            if light.intensity <= 0:
                continue
                
            light_direction = vector_normalize(vector_subtract(light.position, point))
            distance_to_light = vector_magnitude(vector_subtract(light.position, point))
            
            if distance_to_light > 0.01:
                attenuation = 1.0 / (1.0 + 0.05 * distance_to_light + 0.01 * distance_to_light * distance_to_light)
            else:
                attenuation = 1.0
            
            in_shadow = False
            if distance_to_light < 20:
                in_shadow = self.is_in_shadow_fast(point, light_direction, light.position)
            shadow_factor = 0.3 if in_shadow else 1.0
            
            diffuse_intensity = max(0, dot_product(normal, light_direction))
            
            specular_intensity = 0.0
            if material.shininess > 1:
                half_vector = vector_normalize(vector_add(light_direction, vector_multiply(view_direction, -1)))
                specular_intensity = max(0, dot_product(normal, half_vector))
                specular_intensity = specular_intensity ** (material.shininess / 2)
            
            effective_intensity = light.intensity * attenuation * shadow_factor
            
            for i in range(3):
                diffuse = material.diffuse[i] * light.color[i] * diffuse_intensity * effective_intensity
                specular = material.specular[i] * light.color[i] * specular_intensity * effective_intensity
                color[i] += diffuse + specular
        
        for i in range(3):
            color[i] += material.ambient[i]
            color[i] = clamp(color[i], 0.0, 1.0)
        
        return color
    
    def is_in_shadow_fast(self, point, light_direction, light_position):
        """Detección de sombras RÁPIDA"""
        distance_to_light = vector_magnitude(vector_subtract(light_position, point))
        shadow_ray_origin = vector_add(point, vector_multiply(light_direction, 0.001))
        
        for obj in self.objects:
            if not isinstance(obj, Plane):
                t = obj.ray_intersect(shadow_ray_origin, light_direction)
                if t is not None and 0.001 < t < distance_to_light - 0.001:
                    return True
        return False
    
    def get_ray_direction(self, x, y):
        """Calcula la dirección del rayo"""
        px = (2.0 * x / self.render_width) - 1.0
        py = 1.0 - (2.0 * y / self.render_height)
        
        px *= self.aspect_ratio * math.tan(math.radians(self.fov / 2.0))
        py *= math.tan(math.radians(self.fov / 2.0))
        
        direction = vector_normalize([px, py, -1])
        return direction
    
    def glClear(self):
        """Limpia la pantalla"""
        self.screen.fill((18, 18, 22))
    
    def glRender(self):
        """Renderiza la escena en HD 720p"""
        if self.raytracing_completed:
            if self.rendered_surface:
                self.screen.blit(self.rendered_surface, (0, 0))
            return
        
        if self.rendered_surface is None:
            self.rendered_surface = pygame.Surface((self.render_width, self.render_height))
        
        # Renderizar 3 líneas por frame (buen balance)
        lines_per_frame = 3
        
        for line_offset in range(lines_per_frame):
            if self.current_line >= self.render_height:
                self.raytracing_completed = True
                print("\n✨ ¡Renderizado HD 720p completado!")
                print(f"   Alta calidad alcanzada: {self.render_width}x{self.render_height}")
                break
            
            y = self.current_line
            
            for x in range(self.render_width):
                ray_direction = self.get_ray_direction(x + 0.5, y + 0.5)
                color = self.cast_ray(self.camera_position, ray_direction)
                
                gamma_corrected = [pow(clamp(color[i], 0.0, 1.0), 1.0/2.2) for i in range(3)]
                pygame_color = [int(gamma_corrected[i] * 255) for i in range(3)]
                
                self.rendered_surface.set_at((x, y), pygame_color)
            
            self.current_line += 1
        
        # Mostrar progreso
        if self.rendered_surface:
            current_height = min(self.current_line, self.render_height)
            if current_height > 0:
                current_surface = self.rendered_surface.subsurface((0, 0, self.render_width, current_height))
                self.screen.blit(current_surface, (0, 0))
    
    def save_bmp(self, filename):
        """Guarda la imagen HD 720p"""
        if self.rendered_surface and self.raytracing_completed:
            pygame.image.save(self.rendered_surface, filename)
            print(f"\n✨ ¡IMAGEN HD 720p GUARDADA!")
            print(f"   Archivo: {filename}")
            print(f"   Resolución: {self.width}x{self.height}")
            print(f"   Calidad: Excelente - Sin pixelado")
        else:
            pygame.image.save(self.screen, filename)
            print(f"⚠ Imagen parcial guardada: {filename}")
    
    def reset_render(self):
        """Reinicia el renderizado"""
        self.raytracing_completed = False
        self.rendered_surface = None
        self.current_line = 0