import pygame
import math
import serial

# ---------------------------------
# Bluetooth Serial Configuration
# ---------------------------------
PORT = "COM22"     # <-- Update this for your Bluetooth COM port
SPEED = 9600
ser = serial.Serial(PORT, SPEED, timeout=1)

# ---------------------------------
# Pygame Window Setup
# ---------------------------------
WIDTH, HEIGHT = 900, 650
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("MPU6050 Bluetooth 3D Cube Viewer")
clock = pygame.time.Clock()

# ---------------------------------
# Cube Geometry
# ---------------------------------
vertices = [
    [-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1],
    [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]
]

faces = [
    (0, 1, 2, 3),  # back
    (4, 5, 6, 7),  # front
    (0, 1, 5, 4),  # bottom
    (2, 3, 7, 6),  # top
    (1, 2, 6, 5),  # right
    (0, 3, 7, 4)   # left
]

colors = [
    (255, 80, 80), (80, 255, 80), (80, 80, 255),
    (255, 255, 100), (80, 255, 255), (255, 80, 255)
]

SCALE = 110
CENTER_X, CENTER_Y = WIDTH // 2, HEIGHT // 2

# ---------------------------------
# Math Helpers
# ---------------------------------
def rotate(vx, vy, vz, ax, ay, az):
    # Rotate around X-axis
    cosx, sinx = math.cos(ax), math.sin(ax)
    vy, vz = vy * cosx - vz * sinx, vy * sinx + vz * cosx

    # Rotate around Y-axis
    cosy, siny = math.cos(ay), math.sin(ay)
    vx, vz = vx * cosy + vz * siny, -vx * siny + vz * cosy

    # Rotate around Z-axis
    cosz, sinz = math.cos(az), math.sin(az)
    vx, vy = vx * cosz - vy * sinz, vx * sinz + vy * cosz

    return vx, vy, vz

def project(x, y, z):
    """Simple perspective projection"""
    factor = SCALE / (z + 5)
    x2d = x * factor + CENTER_X
    y2d = -y * factor + CENTER_Y
    return int(x2d), int(y2d)

# ---------------------------------
# Main Loop
# ---------------------------------
angle_x = angle_y = angle_z = 0.0
running = True

while running:
    screen.fill((10, 10, 20))

    # Read data from Arduino Bluetooth
    if ser.in_waiting:
        try:
            data = ser.readline().decode().strip()
            if data:
                ax, ay, az, gx, gy, gz = map(int, data.split(","))
                # Adjusted scaling to make rotation smoother
                angle_x = math.radians(ax / 18000 * 90)
                angle_y = math.radians(ay / 18000 * 90)
                angle_z = math.radians(az / 18000 * 90)
        except Exception:
            pass

    # Transform vertices
    rotated = [rotate(x, y, z, angle_x, angle_y, angle_z) for (x, y, z) in vertices]

    # Sort faces by depth (painter's algorithm)
    depths = [(i, sum(rotated[v][2] for v in f) / 4.0) for i, f in enumerate(faces)]
    depths.sort(key=lambda x: x[1], reverse=True)

    # Draw cube
    for face_index, _ in depths:
        face = faces[face_index]
        pts = [project(*rotated[v]) for v in face]
        pygame.draw.polygon(screen, colors[face_index], pts)

    # Handle events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
ser.close()
