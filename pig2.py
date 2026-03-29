import random
import argparse
import time

# Keep dice results consistent for testing
random.seed(0)


class Die:
    # Simulates a single die roll
    def roll(self):
        return random.randint(1, 6)


class Player:
    # Base class for a human player
    def __init__(self, name):
        self.name = name
        self.total_score = 0

    def add_points(self, points):
        # Add points to total score
        self.total_score += points

    def reset_score(self):
        # Reset score for new game
        self.total_score = 0

    def get_choice(self, turn_score):
        # Human player manually chooses
        choice = input("Enter 'r' to roll or 'h' to hold: ").strip().lower()
        while choice not in ("r", "h"):
            choice = input("Invalid input. Enter 'r' or 'h': ").strip().lower()
        return choice


class ComputerPlayer(Player):
    # Inherits from Player (Inheritance)
    # Uses a simple strategy to decide moves
    def get_choice(self, turn_score):
        # Strategy: hold at min(25, 100 - current score)
        hold_value = min(25, 100 - self.total_score)

        if turn_score >= hold_value:
            print(f"{self.name} chooses to hold.")
            return "h"

        print(f"{self.name} chooses to roll.")
        return "r"


class PlayerFactory:
    # Factory Pattern: creates correct player type
    @staticmethod
    def create_player(player_type, name):
        if player_type.lower() == "computer":
            return ComputerPlayer(name)
        return Player(name)


class PigGame:
    # Main game logic
    WINNING_SCORE = 100

    def __init__(self, player_types):
        # Use Factory to create players
        self.players = [
            PlayerFactory.create_player(player_types[i], f"Player {i+1}")
            for i in range(len(player_types))
        ]
        self.die = Die()
        self.current_player_index = 0

    def get_current_player(self):
        return self.players[self.current_player_index]

    def switch_turn(self):
        # Move to next player
        self.current_player_index = (self.current_player_index + 1) % len(self.players)

    def reset_game(self):
        # Reset all player scores
        for player in self.players:
            player.reset_score()
        self.current_player_index = 0

    def play_turn(self, player):
        # Handles one player's turn
        turn_score = 0
        last_roll = "N/A"

        while True:
            print(f"\n{player.name}'s turn")
            print(f"Last roll: {last_roll}")
            print(f"Turn score: {turn_score}")
            print(f"Total score: {player.total_score}")

            # Works for BOTH human + computer
            choice = player.get_choice(turn_score)

            if choice == "r":
                last_roll = self.die.roll()
                print(f"{player.name} rolled {last_roll}")

                # Rolling a 1 ends turn
                if last_roll == 1:
                    print("Rolled a 1 → turn ends, no points.")
                    return 0

                turn_score += last_roll

            else:
                print(f"{player.name} holds and gains {turn_score} points.")
                return turn_score

    def play(self):
        # Runs full game until someone wins
        print("Welcome to the Pig Game!")

        while True:
            player = self.get_current_player()

            points = self.play_turn(player)
            player.add_points(points)

            print(f"{player.name}'s total score: {player.total_score}")

            # Check win condition
            if player.total_score >= self.WINNING_SCORE:
                print(f"\n{player.name} wins with {player.total_score} points!")
                break

            self.switch_turn()


class TimedGameProxy:
    # Proxy Pattern: wraps PigGame and adds time limit
    def __init__(self, game):
        self.game = game

    def reset_game(self):
        # Pass-through method
        self.game.reset_game()

    def play(self):
        print("Timed Game Started (60 seconds)")
        start_time = time.time()

        while True:
            # Stop if time runs out
            if time.time() - start_time >= 60:
                self.declare_winner()
                break

            player = self.game.get_current_player()

            points = self.game.play_turn(player)
            player.add_points(points)

            print(f"{player.name}'s total score: {player.total_score}")

            # Normal win condition
            if player.total_score >= self.game.WINNING_SCORE:
                print(f"\n{player.name} wins!")
                break

            # Check time again after turn
            if time.time() - start_time >= 60:
                self.declare_winner()
                break

            self.game.switch_turn()

    def declare_winner(self):
        # Decide winner based on highest score
        print("\nTime is up!")

        highest = max(p.total_score for p in self.game.players)
        winners = [p for p in self.game.players if p.total_score == highest]

        if len(winners) == 1:
            print(f"{winners[0].name} wins with {winners[0].total_score} points!")
        else:
            print("It's a tie between:")
            for p in winners:
                print(f"{p.name} ({p.total_score})")


def get_args():
    # Handles command line arguments
    parser = argparse.ArgumentParser()

    parser.add_argument("--player1", choices=["human", "computer"], default="human")
    parser.add_argument("--player2", choices=["human", "computer"], default="human")
    parser.add_argument("--timed", action="store_true")
    parser.add_argument("--numGames", type=int, default=1)

    return parser.parse_args()


if __name__ == "__main__":
    args = get_args()

    if args.numGames < 1:
        print("Must play at least 1 game.")
    else:
        player_types = [args.player1, args.player2]

        for i in range(1, args.numGames + 1):
            print(f"\n--- Game {i} ---")

            base_game = PigGame(player_types)

            # Use Proxy only if --timed is enabled
            if args.timed:
                game = TimedGameProxy(base_game)
            else:
                game = base_game

            game.reset_game()
            game.play()