import pygame
from pygame.sprite import Group

from game_settings import Settings
from ship import Ship
import game_functions as gf
from alien import Alien
from game_stats import GameStats
from button import Button
from scoreboard import Scoreboard


def run_game():
	# Initialize screen and create a screen object
	pygame.init()
	# Initialize settings
	game_settings = Settings()

	screen = pygame.display.set_mode((game_settings.screen_width, 
		game_settings.screen_height))
	pygame.display.set_caption("Alien Invasion")

	# Make the play button
	play_button = Button(game_settings, screen, "Play")

	# Create an instance to store game statistics and create a scoreboard.
	stats = GameStats(game_settings)
	sb = Scoreboard(game_settings, screen, stats)

	# Make a ship
	ship = Ship(game_settings, screen)
	# Make a group to store bullets
	bullets = Group()
	# Make a fleet of aliens
	aliens = Group()
	gf.create_fleet(game_settings, screen, ship, aliens)

	# Start the main loop for the game
	while True:
		# Watch for keyboard and mouse events
		gf.check_events(game_settings, screen, stats, sb, play_button, ship,
		 aliens, bullets)
		if stats.game_active:
			gf.update_characters(game_settings, screen, stats, sb, ship, aliens, bullets)
		gf.update_screen(game_settings, screen, stats, sb, ship, aliens, 
			bullets, play_button)

run_game()