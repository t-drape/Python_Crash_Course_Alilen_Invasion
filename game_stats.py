import json

class GameStats():
	"""Track statistics for Alien Invasion."""

	def __init__(self, game_settings):
		"""Initialize statistics."""
		self.game_settings = game_settings
		self.reset_stats()
		self.game_active = False

		# High score should never be reset
		new_high_score = self.open_file()

		self.high_score = 0

		if new_high_score > self.high_score:
			self.high_score = new_high_score


	def open_file(self):
		"""Open and read from file."""
		# High score should never be reset
		filename = "Desktop/Main/Python Crash Course/Part 2/Alien Invasion/high_score.json"
		with open(filename) as f_obj:
			new_high_score = json.load(f_obj)
			return new_high_score

	def reset_stats(self):
		"""Initialize statistics that can change during the game."""
		self.ships_left = self.game_settings.ship_limit
		self.score = 0
		self.level = 1