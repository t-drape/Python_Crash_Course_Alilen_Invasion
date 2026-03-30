import sys
from time import sleep

import pygame

import json

from bullet import Bullet
from alien import Alien


def check_keydown_events(event, game_settings, stats, screen, sb, ship,
 bullets, aliens):
	"""Respond to keypresses."""
	if event.key == pygame.K_RIGHT:
		# Move the ship to the right
		ship.moving_right = True
	elif event.key == pygame.K_LEFT:
		ship.moving_left = True
	elif event.key == pygame.K_UP:
		ship.moving_up = True
	elif event.key == pygame.K_DOWN:
		ship.moving_down = True
	elif event.key == pygame.K_SPACE:
		fire_bullet(game_settings, stats, screen, ship, bullets)
	elif event.key == pygame.K_q:
		filename = ("Desktop/Main/Python Crash Course/Part 2/Alien Invasion/high_score.json")
		with open(filename, 'w') as f_obj:
			json.dump(sb.stats.high_score, f_obj)
		sys.exit()
	elif event.key == pygame.K_p:
		button_clicked = True
		start_game(game_settings, button_clicked, screen, stats, sb, 
			ship, aliens, bullets)


def check_keyup_events(event, ship):
	"""Respond to key lifts."""
	if event.key == pygame.K_RIGHT:
		ship.moving_right = False
	elif event.key == pygame.K_LEFT:
		ship.moving_left = False
	elif event.key == pygame.K_UP:
		ship.moving_up = False
	elif event.key == pygame.K_DOWN:
		ship.moving_down = False


def check_events(game_settings, screen, stats, sb, play_button, ship,
 aliens, bullets):
	"""Respond to keypresses and mouse events."""
	for event in pygame.event.get():
		if event.type == pygame.QUIT:
			sys.exit()

		elif event.type == pygame.KEYDOWN:
			check_keydown_events(event, game_settings, stats, screen,
			 sb, ship, bullets, aliens)
		elif event.type == pygame.KEYUP:
			check_keyup_events(event, ship)
		elif event.type == pygame.MOUSEBUTTONDOWN:
			mouse_x, mouse_y = pygame.mouse.get_pos()
			check_play_button(game_settings, screen, stats, sb, play_button,
			 ship, aliens, bullets, mouse_x, mouse_y)


def start_game(game_settings, button_clicked, screen, stats, sb, ship,
 aliens, bullets):
	"""Start a new game."""
	if button_clicked and not stats.game_active:
		# Reset the game settings
		game_settings.initialize_dynamic_settings()

		# Hide the mouse cursor
		pygame.mouse.set_visible(False)
		# Reset game statistics
		stats.reset_stats()
		stats.game_active = True

		# Reset the scoreboard images
		sb.prep_score()
		sb.prep_high_score()
		sb.prep_level()
		sb.prep_ships()

		# Empty the aliens and bullets
		aliens.empty()
		bullets.empty()

		# Create a new fleet and center the ship
		create_fleet(game_settings, screen, ship, aliens)
		ship.center_ship()


def check_play_button(game_settings, screen, stats, sb, play_button, ship, 
	aliens, bullets, mouse_x, mouse_y):
	"""Start a new game when the player clicks the "Play" button."""
	button_clicked = play_button.rect.collidepoint(mouse_x, mouse_y)
	start_game(game_settings, button_clicked, screen, stats, sb,
 ship, aliens, bullets)
	


def update_screen(game_settings, screen, stats, sb, ship,
 aliens, bullets, play_button):
	"""Update images on the screen and flip to the new screen."""
	# Redraw the screen through each pass through the loop
	screen.fill(game_settings.bg_color)

	# Redraw all bullets behind ship and aliens.
	for bullet in bullets.sprites():
		bullet.draw_bullet()

	ship.blitme()
	aliens.draw(screen)

	# Draw the score information.
	sb.show_score()

	# Draw button if game inactive
	if not stats.game_active:
		play_button.draw_button()



	# Make the most recently drawm screen visible.
	pygame.display.flip()

def update_bullets(game_settings, screen, stats, sb, ship, aliens, bullets):
	"""Update position of bullets and get rid of old bullets."""
	# Update bullets
	bullets.update()

	# Remove old bullets
	for bullet in bullets.copy():
		if bullet.rect.bottom <= 0:
			bullets.remove(bullet)

	# Check for any bullets that have hit aliens.
	# If so, remove both the alien and bullet from respective group
	check_bullet_alien_collisions(game_settings, screen, stats, sb,
 ship, aliens, bullets)


def fire_bullet(game_settings, stats, screen, ship, bullets):
	"""Fire a new bullet if limit has not been reached"""
	# Create a new bullet and add it to group
	if len(bullets) < game_settings.bullets_allowed:
		new_bullet = Bullet(game_settings, stats, screen, ship)
		bullets.add(new_bullet)


def get_number_aliens_x(game_settings, alien_width):
	"""Determine the number of aliens that fit in a single row."""
	available_space_x = game_settings.screen_width - 2 * alien_width
	number_aliens_x = int(available_space_x / (2 * alien_width))
	return number_aliens_x


def get_number_rows(game_settings, ship_height, alien_height):
	"""Determine the numbedr of rows of aliens that fit on the screen."""
	available_height = (game_settings.screen_height - 
		(3 * alien_height) - ship_height)
	rows = int(available_height / (2 * alien_height))
	return rows


def create_alien(game_settings, screen, aliens, alien_number, row):
	"""Create an alien and place it in a row."""
	alien = Alien(game_settings, screen)
	alien_width = alien.rect.width
	alien.x = alien_width + 2 * alien_width * alien_number
	alien.rect.x = alien.x
	alien.rect.y = alien.rect.height + 2 * alien.rect.height * row
	aliens.add(alien)


def create_fleet(game_settings, screen, ship, aliens):
	"""Create a fleet full of aliens."""
	# Create an alien and find the number that can fit in a row
	alien = Alien(game_settings, screen)
	number_aliens_x = get_number_aliens_x(game_settings, alien.rect.width)
	rows = get_number_rows(game_settings, ship.rect.height, alien.rect.height)

	for row in range(rows):
		for alien_number in range(number_aliens_x):
			create_alien(game_settings, screen, aliens, alien_number, row)


def check_fleet_edges(game_settings, aliens):
	"""Respond appropriately if any aliens have reached an edge."""
	for alien in aliens.sprites():
		if alien.check_edges():
			change_fleet_direction(game_settings, aliens)
			break


def change_fleet_direction(game_settings, aliens):
	"""Drop the entire fleet and change its direction."""
	for alien in aliens.sprites():
		alien.rect.y += game_settings.fleet_drop_speed
	game_settings.fleet_direction *= -1


def ship_hit(game_settings, screen, stats, sb, ship, aliens, bullets):
	"""Respond to ship being hit by alien."""
	# Decrement ships left
	if stats.ships_left > 0:
		stats.ships_left -= 1

		# Update scoreboard.
		sb.prep_ships()

		# Empty the list of aliens and bullets.
		aliens.empty()
		bullets.empty()

		# Create a new fleet and center the ship
		create_fleet(game_settings, screen, ship, aliens)
		ship.center_ship()

		# Pause
		sleep(0.5)
	else:
		stats.game_active = False
		pygame.mouse.set_visible(True)


def check_aliens_bottom(game_settings, screen, stats, 
	sb, ship, aliens, bullets):
	"""Check if any aliens have reached the bottom of the screen."""
	screen_rect = screen.get_rect()
	for alien in aliens.sprites():
		if alien.rect.bottom >= screen_rect.bottom:
			# Treat this the same way as a collision.
			ship_hit(game_settings, screen, stats, sb, ship, aliens, bullets)
			break


def update_aliens(game_settings, screen, stats, sb, ship, aliens, bullets):
	"""
	Check if the fleet is at an edge,
		and then update the positions of all aliens in the fleet.
	"""
	check_fleet_edges(game_settings, aliens)
	aliens.update()

	# Look for alien-ship collisions
	if pygame.sprite.spritecollideany(ship, aliens):
		ship_hit(game_settings, screen, stats, sb, ship, aliens, bullets)

	# Look for aliens hitting the bottom of the screen
	check_aliens_bottom(game_settings, screen, stats, sb, 
		ship, aliens, bullets)


def start_new_level(game_settings, screen, ship, aliens, bullets, stats,
 sb):
	"""Start a new level."""
	if len(aliens) == 0:
		# Increment level
		stats.level += 1
		sb.prep_level()
		# Destroy existing bullets, speed up game, and create new fleet.
		bullets.empty()
		game_settings.increase_speed()
		create_fleet(game_settings, screen, ship, aliens)

def check_bullet_alien_collisions(game_settings, screen, stats, sb,
 ship, aliens, bullets):
	"""Respond to bullet-alien collisions."""
	# Remove any bullets and aliens that have collided
	collisions = pygame.sprite.groupcollide(bullets, aliens, True, True)

	if collisions:
		for aliens in collisions.values():
			stats.score += game_settings.alien_points * len(aliens)
			sb.prep_score()
		check_high_scores(stats, sb)

	start_new_level(game_settings, screen, ship, aliens, bullets, stats,
 sb)


def check_high_scores(stats, sb):
	"""Check to see if there's a new high score."""
	if stats.score > stats.high_score:
		stats.high_score = stats.score
		sb.prep_high_score()


def update_characters(game_settings, screen, stats, sb, ship, aliens, bullets):
	"""Update all characters on screen."""
	ship.update()
	update_bullets(game_settings, screen, stats, sb, ship, 
		aliens, bullets)
	update_aliens(game_settings, screen, stats, sb, ship, aliens,
	 bullets)