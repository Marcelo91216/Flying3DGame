import pygame
import random
import numpy
import numba

# Constants
PATH_IMAGES="assets/imgs/"

WINDOW_WIDTH=800
WINDOW_HEIGHT=600

COLOR_WHITE=(255, 255, 255)
COLOR_BLACK=(0, 0, 0)
COLOR_BLUE=(0, 0, 255)

HRES=120        # Horizontal Resolution
HALF_VRES=100   # Half Vertical Resolution

MOD=HALF_VRES/60    # Scaling Factor (60° FOV)

def players_movement(posx, posy, rot, keys, et):
    '''Process the movement of the player into the game'''
    if keys[ord('a')]: # LEFT
        rot -= 0.005*et
    elif keys[ord('d')]:   # RIGHT
        rot += 0.005*et
    elif keys[ord('w')]:    # FRONT
        posx, posy = posx + numpy.cos(rot)*0.005*et, posy + numpy.sin(rot)*0.005*et
    elif keys[ord('s')]:    # BACK
        posx, posy = posx - numpy.cos(rot)*0.005*et, posy - numpy.sin(rot)*0.005*et
        
    return posx, posy, rot

@numba.njit()
def new_frame(posx, posy, rot, frame, sky, floor):
    '''Process each frame of the image'''
    global HRES, HALF_VRES, MOD
    for i in range(HRES):   # Get the horizontal rotation of the "camera" to get its SIN and COS
        rot_i = rot + numpy.deg2rad(i/MOD - 30)
        sin, cos, cos2 = numpy.sin(rot_i), numpy.cos(rot_i), numpy.cos(numpy.deg2rad(i/MOD - 30))
        frame[i][:] = sky[int(numpy.rad2deg(rot_i)%359)][:]/255
        
        for j in range(HALF_VRES):  # Process each pixel vertically
            n = (HALF_VRES/(HALF_VRES-j))/cos2
            x, y = posx + cos*n, posy + sin*n
            
            shade = 0.1 + 0.9*(1-j/HALF_VRES)   # Make the background more darker
            
            xx, yy = int(x*2%1*99), int(y*2%1*99)
            frame[i][HALF_VRES*2-j-1] = shade*floor[xx][yy]/255
    
    return frame

def rendering_entities(player_posx, player_posy, player_rot, entity_x, entity_y, entity_sprite, entity_spsize, scale_to=1):
    """Render the entities of the game"""
    if (entity_x-player_posx)!=0:
        angle = numpy.arctan(entity_y-player_posy)
    else:
        angle = numpy.arctan((entity_y-player_posy)/(entity_x-player_posx))
    if abs(player_posx + numpy.cos(angle) - entity_x) > abs(player_posx - entity_x):
        angle = (angle - numpy.pi) % (2 * numpy.pi)
    anglediff = (player_rot - angle) % (2 * numpy.pi)
    if anglediff > 11 * numpy.pi/6 or anglediff < numpy.pi / 6:
        dist = numpy.sqrt((player_posx - entity_x)**2 + (player_posy - entity_y)**2)
        cos2 = numpy.cos(anglediff)
        scaling = min(1/dist, 2) / cos2
        vert = 300 + 300*scaling - scaling*entity_spsize[1]/2
        hor = 400 - 800*numpy.sin(anglediff) - scaling*entity_spsize[0]/2
        spsurf = pygame.transform.scale(entity_sprite, scaling*entity_spsize*scale_to)
        return spsurf, (hor, vert)

def main():
    '''Main function that will start to run the game'''
    pygame.init()
    pygame.font.init()
    pygame.display.set_caption("Flying Game")
    
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    running = True
    clock = pygame.time.Clock()
    
    # Pre-Setting 
    player_posx, player_posy, player_rot = 0, 0, 0
    
    frame = numpy.random.uniform(0, 1, (HRES, HALF_VRES*2, 3))
    sky = pygame.image.load(f"{PATH_IMAGES}skybox.jpg")
    sky = pygame.surfarray.array3d(pygame.transform.scale(sky, (360, HALF_VRES*2)))
    
    floor = pygame.image.load(f"{PATH_IMAGES}floor.png")
    floor = pygame.surfarray.array3d(floor)
    
    bird = pygame.image.load(f'{PATH_IMAGES}bird.png')
    bird_spsize = numpy.asarray(bird.get_size())
    
    bird_x, bird_y, tree_rot = 30, 30, 0
    bird_cooldown = 450
    bird_prior = 0
    
    # Main loop running
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                
        # Logic of the game
        now = pygame.time.get_ticks()
        
        player_posx, player_posy, player_rot = players_movement(player_posx, player_posy, player_rot, pygame.key.get_pressed(), clock.tick())
        
        pygame.display.set_caption(f"SkyFlying Game - FPS: {int(clock.get_fps())}")
        
        if now - bird_prior > bird_cooldown:
            bird_x += random.randint(-10, 10)
            bird_y += random.randint(-10, 10)
            bird_prior = now
        
        # Logic of rendering
        surf = pygame.surfarray.make_surface(frame*255)
        surf = pygame.transform.scale(surf, (WINDOW_WIDTH, WINDOW_HEIGHT))
        
        frame = new_frame(player_posx, player_posy, player_rot, frame, sky, floor)

        render_bird = rendering_entities(player_posx, player_posy, player_rot, bird_x, bird_y, bird, bird_spsize, scale_to=2)
        
        if render_bird is not None:
            surf.blit(*render_bird)
                
        # Rendering the images
        screen.blit(surf, (0, 0))
        
        # Updates of the game
        pygame.display.update()


if __name__ == "__main__":
    main()
    pygame.quit()