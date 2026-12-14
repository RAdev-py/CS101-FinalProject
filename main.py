import pygame
import math
pygame.init()
import Astar

window_width = 1500
window_height = 800

# Set window size
screen = pygame.display.set_mode((window_width, window_height)) 

clock = pygame.time.Clock()
frame_count = 0

delta_time = 0.1
movement_speed_multiplier = 2.0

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
#adds the small area of the map centered around the player onto an estimate of the whole map
map_view = {}
horizontal_cells = int(window_width // cell_size)
vertical_cells = int(window_height // cell_size)
for x in range(horizontal_cells):
    for y in range(vertical_cells):
        map_view[(x,y)] = "Empty"
    

#Stores how large the area is
view_size = 5

moving_up = False
moving_down = False
moving_right = False
moving_left = False
mouse_drag = False
ahead_cell = (0,0)
enable_astar = False


grid_dict = {}
# cell_size = math.gcd(window_height, window_width)
# print(math.gcd(window_height, window_height))

#Populates map view
def update_map_view():
    player_center = (player_x//cell_size, player_y//cell_size)
    for i in range(view_size**2):
        grid_x = player_center[0] - view_size//2 + i % view_size
        grid_y = player_center[1] - view_size//2 + i // view_size
        map_view[(grid_x, grid_y)] = grid_dict.get((grid_x, grid_y)).get("Status") if grid_dict.get((grid_x, grid_y)) else None

def pick_look_ahead_cell(path):
    for i in range (len(path)):
        if (player_x//cell_size, player_y//cell_size) == path[i]:
            #looks ahead 1 cell, if there are less than 1 cell, returns the last cell
            return path[i+1] if i+1 < len(path) else path[-1]
    return path[-1]

def angle_diff(a, b):
    return (a - b + math.pi) % (2 * math.pi) - math.pi

def head_to(node):
    global moving_up, moving_down, moving_left, moving_right
    moving_up, moving_down, moving_left, moving_right = False, False, False, False
    dist = math.dist((player_x, player_y), (node[0]*cell_size + cell_size/2, node[1]*cell_size + cell_size/2))
    center_to_node = math.atan2(player_y - (node[1]*cell_size + cell_size/2), node[0]*cell_size + cell_size/2 - player_x)
    angle_to_node = angle_diff(center_to_node, theta)
    if dist >= 10: 
        if angle_to_node > math.pi/72:
            moving_left = True
        elif angle_to_node < -math.pi/72:
            moving_right = True
        else:
            moving_up = True


for row in range(window_width // cell_size):
    for col in range(window_height // cell_size):
        grid_dict[(row, col)] = {"Rect": pygame.Rect((row * cell_size, col * cell_size), (cell_size, cell_size)), "Status" : "Empty"}

colors_dict = {
    "Empty" : (255, 255, 255),
    "Filled" : (100, 100, 100)
}

last_cell = None

while running:
    #updates the current screen
    screen.fill((255, 255, 255))

    for cell in grid_dict.values():
        pygame.draw.rect(screen, colors_dict[cell["Status"]], cell["Rect"], 0)

    goal_rect = pygame.Rect((1450, 750), (cell_size, cell_size)) 
    # Draw goal to the screen
    pygame.draw.rect(screen, (0, 255, 0), goal_rect)
    
    #updates the robot
    robot_surface = pygame.Surface((cell_size, cell_size), pygame.SRCALPHA)
    player_rect = pygame.Rect((cell_size/4, cell_size/4), (cell_size/2, cell_size/2)) 
    # Draw player to the screen    
    pygame.draw.rect(robot_surface, (0, 0, 0), player_rect) 
    rotated = pygame.transform.rotate(robot_surface, math.degrees(theta))
    rotated_rect = rotated.get_rect(center=(player_x, player_y))
    screen.blit(rotated, (rotated_rect.x, rotated_rect.y))

    

    #Setup for A* pathfinding
    if enable_astar:
        update_map_view()
        if frame_count % 5 == 0:
            Astar_path = Astar.Astar_pathfind(map_view, (29,15), (int(player_x//cell_size), int(player_y//cell_size)))
            frame_count = 0
        ahead_cell = pick_look_ahead_cell(Astar_path)
        head_to(ahead_cell)
        frame_count += 1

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
    elif moving_left:
        left_wheel_v = -base_v
        right_wheel_v = base_v
    left_wheel_v *= movement_speed_multiplier
    right_wheel_v *= movement_speed_multiplier
    if moving_up or moving_down:
        acceleration += 25 * delta_time
    else: 
        acceleration = 0
    #Movement handling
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
            if event.key == pygame.K_SPACE:
                enable_astar = not enable_astar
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
        #Obstacle Drawing detection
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