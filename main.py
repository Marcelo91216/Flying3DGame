import pygame
import numpy

# Constants
WINDOW_WIDTH=800
WINDOW_HEIGHT=600

COLOR_WHITE=(255, 255, 255)
COLOR_BLACK=(0, 0, 0)
COLOR_BLUE=(0, 0, 255)

HRES=120        # Horizontal Resolution
HALF_VRES=100   # Half Vertical Resolution

MOD=HALF_VRES/60    # Scaling Factor (60° FOV)

def players_movement(posx, posy, rot, keys):
    '''Process the movement of the player into the game'''
    if keys[ord('a')]: # LEFT
        rot -= 0.1
    elif keys[ord('d')]:   # RIGHT
        rot += 0.1
    elif keys[ord('w')]:    # FRONT
        posx, posy = posx + numpy.cos(rot)*0.1, posy + numpy.sin(rot)*0.1
    elif keys[ord('s')]:    # BACK
        posx, posy = posx - numpy.cos(rot)*0.1, posy - numpy.sin(rot)*0.1
        
    return posx, posy, rot

def main():
    '''Main function that will start to run the game'''
    pygame.init()
    pygame.font.init()
    pygame.display.set_caption("Testing")
    
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    running = True
    
    # Pre-Setting 
    player_posx, player_posy, player_rot = 0, 0, 0
    
    frame = numpy.random.uniform(0, 1, (HRES, HALF_VRES*2, 3))
    
    # Main loop running
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                
        # Logic of the game
        now = pygame.time.get_ticks()
        
        player_posx, player_posy, player_rot = players_movement(player_posx, player_posy, player_rot, pygame.key.get_pressed())
        
        # Logic of rendering
        surf = pygame.surfarray.make_surface(frame*255)
        surf = pygame.transform.scale(surf, (WINDOW_WIDTH, WINDOW_HEIGHT))
        
        for i in range(HRES):   # Get the horizontal rotation of the "camera" to get its SIN and COS
            rot_i = player_rot + numpy.deg2rad(i/MOD - 30)
            sin, cos = numpy.sin(rot_i), numpy.cos(rot_i)
            
            for j in range(HALF_VRES):  # Process each pixel vertically
                n = HALF_VRES/(HALF_VRES-j)
                x, y = player_posx + cos*n, player_posy + sin*n
                
                # Color the floor with black and white spots
                if int(x)%2 == int(y)%2:
                    frame[i][HALF_VRES*2 - j - 1] = [0, 0, 0]
                else:
                    frame[i][HALF_VRES*2 - j - 1] = [1, 1, 1]
        
        # Rendering the images
        screen.blit(surf, (0, 0))
        
        # Updates of the game
        pygame.display.update()


if __name__ == "__main__":
    main()
    pygame.quit()