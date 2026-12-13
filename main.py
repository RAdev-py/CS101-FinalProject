import pygame
import math

pygame.init()

window_width = 1920
window_height = 1080

# Set window size
screen = pygame.display.set_mode((window_width, window_height)) 

clock = pygame.time.Clock()

delta_time = 0.1

running = True

left_wheel_v = 0
right_wheel_v = 0
angular_v = 0
player_v = 0
acceleration = 0

cell_size = 50
player_x = cell_size / 2
player_y = cell_size / 2
theta = 0

moving_up = False
moving_down = False
moving_right = False
moving_left = False
mouse_drag = False

grid_dict = {}
# cell_size = math.gcd(window_height, window_width)
# print(math.gcd(window_height, window_height))


for row in range(window_width // cell_size):
    for col in range(window_height // cell_size):
        grid_dict[(row, col)] = {"Rect": pygame.Rect((row * cell_size, col * cell_size), (cell_size, cell_size)), "Status" : "Empty"}

colors_dict = {
    "Empty" : (255, 255, 255),
    "Filled" : (100, 100, 100)
}

last_cell = None

while running:
    screen.fill((255, 255, 255))
    for cell in grid_dict.values():
        pygame.draw.rect(screen, colors_dict[cell["Status"]], cell["Rect"], 0)

    robot_surface = pygame.Surface((cell_size, cell_size), pygame.SRCALPHA)
    player_rect = pygame.Rect((0, 0), (cell_size, cell_size)) 
    # Draw player to the screen
    pygame.draw.rect(robot_surface, (0, 0, 0), player_rect) 
    rotated = pygame.transform.rotate(robot_surface, math.degrees(theta))
    rotated_rect = rotated.get_rect(center=(player_x, player_y))
    screen.blit(rotated, (rotated_rect.x, rotated_rect.y))

    # Update player position based on key press
    left_wheel_v, right_wheel_v = 0, 0
    base_v = 50
    if moving_up:
        left_wheel_v = base_v + acceleration
        right_wheel_v = base_v + acceleration
    elif moving_down:
        left_wheel_v = -base_v - acceleration
        right_wheel_v = -base_v - acceleration
    
    if moving_right:
        left_wheel_v = base_v
        right_wheel_v = -base_v
        # left_wheel_v = base_v + acceleration
        # right_wheel_v = -base_v - acceleration
    elif moving_left:
        left_wheel_v = -base_v
        right_wheel_v = base_v
        # left_wheel_v = -base_v - acceleration
        # right_wheel_v = base_v + acceleration

    # if moving_right:
    #     left_wheel_v = base_v + 30
    #     right_wheel_v = base_v
    # elif moving_left:
    #     left_wheel_v = base_v
    #     right_wheel_v = base_v + 30

    if moving_up or moving_down:
        acceleration += 25 * delta_time
    else: 
        acceleration = 0

    player_v = (right_wheel_v + left_wheel_v) / 2
    angular_v = (right_wheel_v - left_wheel_v) / cell_size
    theta += angular_v * delta_time
    player_x += player_v * math.cos(theta) * delta_time
    player_y -= player_v * math.sin(theta) * delta_time

    for event in pygame.event.get():
        # Check for when user closes window
        if event.type == pygame.QUIT: 
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_w:
                moving_up = True
            if event.key == pygame.K_a:
                moving_left = True
            if event.key == pygame.K_s:
                moving_down = True
            if event.key == pygame.K_d:
                moving_right = True
        if event.type == pygame.KEYUP:
            if event.key == pygame.K_w:
                moving_up = False
            if event.key == pygame.K_a:
                moving_left = False
            if event.key == pygame.K_s:
                moving_down = False
            if event.key == pygame.K_d:
                moving_right = False

        mouse_x, mouse_y = pygame.mouse.get_pos()
        current_cell = (mouse_x // cell_size, mouse_y // cell_size)

        if event.type == pygame.MOUSEBUTTONDOWN:
            if pygame.mouse.get_pressed()[0]:
                mouse_drag = True
                if current_cell != last_cell:
                    current_status = grid_dict[current_cell]["Status"]
                    if current_status == "Filled":
                        grid_dict[current_cell]["Status"] = "Empty"
                    else:
                        grid_dict[current_cell]["Status"] = "Filled"
                last_cell = current_cell

        if event.type == pygame.MOUSEBUTTONUP:
            mouse_drag = False
            last_cell = None

        if event.type == pygame.MOUSEMOTION:
            if mouse_drag:
                if current_cell != last_cell:
                    current_status = grid_dict[current_cell]["Status"]
                    if current_status == "Filled":
                        grid_dict[current_cell]["Status"] = "Empty"
                    else:
                        grid_dict[current_cell]["Status"] = "Filled"
                last_cell = current_cell


    # Display contents on screen
    pygame.display.flip()
    
    # Clamp deltatime to prevent jumps
    delta_time = clock.tick(60) / 1000 
    delta_time = max(0.001, min(0.1, delta_time))
pygame.quit()