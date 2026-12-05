#!/usr/bin/env python3
"""Merge Quest — a tiny choose-your-own-adventure game.

You are a first-time contributor at ForkFest, a fictional open-source
festival. Explore the venue, help people, collect items and karma, and
try to reach the best ending on Demo Day.

The story data (NODES) is kept separate from the engine logic so the
story can be edited without touching the code.

Usage:
    python3 adventure.py            play the game
    python3 adventure.py --help     show command-line help
"""

import argparse
import sys

# ---------------------------------------------------------------------------
# Story data
#
# Each node is a dict:
#   text:    the story text shown to the player
#   ending:  (optional) marks this node as an ending; value is a label
#   choices: list of choice dicts:
#       text:           what the player sees
#       next:           node id to go to
#       alt_next:       (optional) node id used instead of "next" when the
#                       player's score is at least "alt_min_score"
#       alt_min_score:  (optional) score threshold for "alt_next"
#       requires_item:  (optional) inventory item needed to pick this choice
#       requires_score: (optional) minimum score needed to pick this choice
#       gives_item:     (optional) item added to inventory when picked
#       score:          (optional) karma points gained when picked
# ---------------------------------------------------------------------------

NODES = {
    "start": {
        "text": (
            "Welcome to ForkFest, the friendliest open-source festival on Earth!\n"
            "You clutch your contributor badge and a laptop covered in stickers.\n"
            "Demo Day is tonight. What kind of contributor will you be?"
        ),
        "choices": [
            {"text": "Head to the sponsor booths for swag", "next": "booths"},
            {"text": "Join the morning workshop tent", "next": "workshop"},
            {"text": "Go straight to the hackathon hall", "next": "hall"},
            {"text": "Skip it all and head home early", "next": "ending_early"},
        ],
    },
    "booths": {
        "text": (
            "The booth row is buzzing. A robot mascot waves at you, a VR demo\n"
            "has a small crowd, and the coffee line smells amazing."
        ),
        "choices": [
            {
                "text": "Chat with a maintainer and trade stickers",
                "next": "sticker_trade",
                "gives_item": "sticker_pack",
                "score": 1,
            },
            {"text": "Try the VR demo", "next": "vr_demo"},
            {
                "text": "Grab a coffee for later",
                "next": "plaza",
                "gives_item": "coffee",
            },
        ],
    },
    "sticker_trade": {
        "text": (
            "The maintainer loves your laptop stickers and trades you a rare\n"
            "holographic octocat. 'Come find me at Demo Day,' she says."
        ),
        "choices": [
            {"text": "Head to the main plaza", "next": "plaza"},
            {"text": "Try the VR demo before it gets busy", "next": "vr_demo"},
        ],
    },
    "vr_demo": {
        "text": (
            "Halfway through the VR demo the virtual world freezes. The booth\n"
            "volunteer looks panicked — a line is forming behind you."
        ),
        "choices": [
            {
                "text": "Take off the headset and help debug the demo",
                "next": "plaza",
                "gives_item": "vr_badge",
                "score": 2,
            },
            {"text": "Quietly hand the headset back and slip away", "next": "plaza"},
        ],
    },
    "workshop": {
        "text": (
            "In the workshop tent, a Git deep-dive is about to start. Nearby,\n"
            "a nervous beginner is staring at a merge conflict, close to tears."
        ),
        "choices": [
            {
                "text": "Attend the Git deep-dive",
                "next": "plaza",
                "gives_item": "git_skills",
                "score": 1,
            },
            {"text": "Sit down and help the beginner first", "next": "mentor_help"},
        ],
    },
    "mentor_help": {
        "text": (
            "Twenty minutes later the merge conflict is history and the beginner\n"
            "is grinning. 'You're a lifesaver. If you ever need a teammate...'"
        ),
        "choices": [
            {"text": "Head to the main plaza", "next": "plaza", "score": 2},
            {"text": "Swing by the hackathon hall", "next": "hall", "score": 2},
        ],
    },
    "hall": {
        "text": (
            "The hackathon hall is chaos in the best way. A team is forming\n"
            "around a robot project, someone is pitching an idea on a sticky\n"
            "note, and the venue Wi-Fi just went down."
        ),
        "choices": [
            {"text": "Join the robot team", "next": "robot"},
            {"text": "Pitch your own idea", "next": "pitch"},
            {"text": "Volunteer to fix the Wi-Fi", "next": "wifi_fix"},
        ],
    },
    "wifi_fix": {
        "text": (
            "You trace the problem to a kicked-out cable behind the snack table.\n"
            "One click later, two hundred hackers cheer as the Wi-Fi returns."
        ),
        "choices": [
            {"text": "Take a bow and head to the plaza", "next": "plaza", "score": 2},
            {"text": "Join the robot team while you're here", "next": "robot", "score": 2},
        ],
    },
    "plaza": {
        "text": (
            "The main plaza is the heart of ForkFest. Teams are forming for the\n"
            "afternoon build session, and the Demo Day sign-up board is filling up."
        ),
        "choices": [
            {"text": "Join the robot team in the hall", "next": "robot"},
            {"text": "Work on your own pitch", "next": "pitch"},
            {"text": "Take it easy until the evening session", "next": "evening"},
        ],
    },
    "robot": {
        "text": (
            "The robot team welcomes you — then the robot refuses to move.\n"
            "Its motor driver code is a tangle of TODOs. Demo Day is in hours."
        ),
        "choices": [
            {"text": "Dig into the motor code", "next": "motor_debug"},
            {
                "text": "Rewrite the driver from scratch",
                "next": "evening",
                "gives_item": "working_robot",
            },
            {"text": "Wish the team luck and step back", "next": "evening"},
        ],
    },
    "motor_debug": {
        "text": (
            "You add print statements, read the logs, and find it: a pin number\n"
            "off by one. The robot does a happy little spin. The team erupts."
        ),
        "choices": [
            {
                "text": "Celebrate, then prepare for the evening",
                "next": "evening",
                "gives_item": "working_robot",
                "score": 2,
            },
        ],
    },
    "pitch": {
        "text": (
            "Your idea: an app that matches first-time contributors with\n"
            "'good first issue' tickets. A small crowd gathers to hear it."
        ),
        "choices": [
            {
                "text": "Pitch it with full coffee-powered energy",
                "next": "evening",
                "requires_item": "coffee",
                "gives_item": "pitch_star",
                "score": 2,
            },
            {"text": "Pitch it calmly and clearly", "next": "evening", "score": 1},
            {"text": "Lose your nerve and save it for another day", "next": "evening"},
        ],
    },
    "evening": {
        "text": (
            "Evening falls. The final build session is underway, fairy lights\n"
            "are on, and Demo Day judging starts soon. One last push?"
        ),
        "choices": [
            {"text": "Join the night coding session", "next": "night_coding"},
            {"text": "Attend the lightning talks", "next": "demo_prep", "score": 1},
            {"text": "Rest and recharge before judging", "next": "demo_prep"},
        ],
    },
    "night_coding": {
        "text": (
            "The night coding room is quiet except for keyboards and lo-fi beats.\n"
            "A maintainer is pairing with anyone who wants to land one last PR."
        ),
        "choices": [
            {
                "text": "Pair up and polish your project with your Git skills",
                "next": "demo_prep",
                "requires_item": "git_skills",
                "score": 2,
            },
            {
                "text": "Fuel up on coffee and refactor",
                "next": "demo_prep",
                "requires_item": "coffee",
                "score": 1,
            },
            {"text": "Just soak up the vibe", "next": "demo_prep"},
        ],
    },
    "demo_prep": {
        "text": (
            "It's almost judging time. You have a few minutes to get ready.\n"
            "How do you use them?"
        ),
        "choices": [
            {
                "text": "Rehearse the robot demo one last time",
                "next": "judging",
                "requires_item": "working_robot",
                "score": 1,
            },
            {
                "text": "Network with the maintainer you met at the booths",
                "next": "judging",
                "requires_item": "sticker_pack",
                "score": 1,
            },
            {"text": "Wing it — walk straight to judging", "next": "judging"},
        ],
    },
    "judging": {
        "text": (
            "The judges smile. 'So,' they ask, 'what did you build — and who\n"
            "did you build it with?' This is your moment."
        ),
        "choices": [
            {
                "text": "Demo the robot, live",
                "next": "ending_good",
                "alt_next": "ending_best",
                "alt_min_score": 6,
                "requires_item": "working_robot",
            },
            {
                "text": "Present your contributor-matching app",
                "next": "ending_good",
                "alt_next": "ending_best",
                "alt_min_score": 6,
                "requires_item": "pitch_star",
            },
            {"text": "Tell the story of your day at ForkFest", "next": "ending_chill"},
        ],
    },
    # --- Endings -------------------------------------------------------------
    "ending_best": {
        "text": (
            "The judges are floored — not just by what you built, but by how\n"
            "many people you helped along the way. You take home the Best\n"
            "Overall hack award, three new friends, and an invitation to\n"
            "become a maintainer. This is what open source is all about.\n\n"
            "*** BEST ENDING: Community Champion ***"
        ),
        "ending": "best",
    },
    "ending_good": {
        "text": (
            "Your demo lands beautifully. The judges nod, the crowd applauds,\n"
            "and your project gets a 'Most Promising' shout-out. You leave\n"
            "ForkFest tired, happy, and already planning your next PR.\n\n"
            "*** GOOD ENDING: Shipped It ***"
        ),
        "ending": "good",
    },
    "ending_chill": {
        "text": (
            "No trophy — but you met wonderful people, learned a ton, and\n"
            "collected a laptop lid's worth of stickers. Sometimes the real\n"
            "shipped product is the friends you merged along the way.\n\n"
            "*** ENDING: Here for the Community ***"
        ),
        "ending": "chill",
    },
    "ending_early": {
        "text": (
            "You head home early. That evening, your feed fills with ForkFest\n"
            "photos: robots dancing, demos landing, new friends hugging.\n"
            "There's always next year... probably.\n\n"
            "*** ENDING: FOMO ***"
        ),
        "ending": "early",
    },
}

START_NODE = "start"


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------

class Player:
    """Holds the player's state: karma score and inventory."""

    def __init__(self):
        self.score = 0
        self.inventory = set()


def choice_available(choice, player):
    """Return True if the player meets a choice's requirements."""
    item = choice.get("requires_item")
    if item and item not in player.inventory:
        return False
    min_score = choice.get("requires_score")
    if min_score is not None and player.score < min_score:
        return False
    return True


def lock_reason(choice, player):
    """Explain why a choice is locked (for display next to it)."""
    item = choice.get("requires_item")
    if item and item not in player.inventory:
        return "needs: %s" % item.replace("_", " ")
    min_score = choice.get("requires_score")
    if min_score is not None and player.score < min_score:
        return "needs %d karma" % min_score
    return ""


def apply_choice(choice, player):
    """Apply a choice's effects and return the next node id."""
    if choice.get("gives_item"):
        player.inventory.add(choice["gives_item"])
    player.score += choice.get("score", 0)
    alt_next = choice.get("alt_next")
    if alt_next and player.score >= choice.get("alt_min_score", 0):
        return alt_next
    return choice["next"]


def show_status(player):
    items = ", ".join(sorted(i.replace("_", " ") for i in player.inventory))
    print("\n--- Karma: %d | Inventory: %s ---" % (player.score, items or "empty"))


def read_choice(choices, player):
    """Show the choices and read a valid selection from the player."""
    for index, choice in enumerate(choices, start=1):
        if choice_available(choice, player):
            print("  %d) %s" % (index, choice["text"]))
        else:
            print("  %d) %s  [locked — %s]" % (index, choice["text"], lock_reason(choice, player)))
    while True:
        raw = input("Choose a number: ").strip()
        if not raw.isdigit():
            print("Please type the number of your choice.")
            continue
        number = int(raw)
        if not 1 <= number <= len(choices):
            print("Pick a number between 1 and %d." % len(choices))
            continue
        choice = choices[number - 1]
        if not choice_available(choice, player):
            print("That option is locked: %s." % lock_reason(choice, player))
            continue
        return choice


def play(nodes=None, start=START_NODE, input_fn=None):
    """Run the game loop. Returns the ending label reached, or None."""
    # input_fn is accepted for testability; the interactive loop uses input().
    nodes = nodes if nodes is not None else NODES
    player = Player()
    current = start
    print("=== MERGE QUEST: a ForkFest adventure ===\n")
    try:
        while True:
            node = nodes[current]
            print(node["text"])
            if "ending" in node:
                show_status(player)
                print("\nThanks for playing Merge Quest!")
                return node["ending"]
            show_status(player)
            choice = read_choice(node["choices"], player)
            current = apply_choice(choice, player)
            print()
    except (EOFError, KeyboardInterrupt):
        print("\n\nNo input — the festival fades out. See you next year!")
        return None


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Merge Quest — a choose-your-own-adventure game set at a "
                    "fictional open-source festival."
    )
    parser.add_argument(
        "--version", action="version", version="Merge Quest 1.0"
    )
    parser.parse_args(argv)
    play()
    return 0


if __name__ == "__main__":
    sys.exit(main())
