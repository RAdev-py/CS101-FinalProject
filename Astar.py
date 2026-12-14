import math
#Main A* algorithm
def Astar_pathfind(map, goal, start):
    goal_cell = goal
    open_set = {start}
    closed_set = set()
    g_score = {start: 0}
    directions = [(1, 0), (-1, 0), (0, 1), (0, -1)]
    current = start
    came_from = {}
    while open_set:
        current = min(open_set, key=lambda n: g_score.get(n, math.inf) + heuristic(n, goal_cell))
        open_set.discard(current)
        closed_set.add(current)
        if current == goal_cell:
            return backtrack(came_from, current)
        for dir in directions:
            next_cell = (current[0] + dir[0], current[1] + dir[1])
            if next_cell not in closed_set and next_cell in map.keys():
                temp_g = gcost(current, next_cell, g_score[current],map)
                if temp_g < g_score.get(next_cell, math.inf):
                    came_from[next_cell] = current
                    g_score[next_cell] = temp_g
                    open_set.add(next_cell)
    return []



#Steps constructor
def backtrack(came_from, current):
    path = [current]
    while current in came_from:
        current = came_from[current]
        path.append(current)
    return path[::-1]

#h(n)
def heuristic(n,goal_cell):
    return sum(abs(a - b) for a, b in zip(n, goal_cell))
#g(n)
def gcost(n,next,current_g,map):
    if map[next] != "Empty":
        return math.inf
    return current_g + 1
