#!/usr/bin/env python3
"""Automated checks for Merge Quest (adventure.py).

Run with plain Python — no third-party test framework needed:

    python3 test_adventure.py

Exits with status 0 when every check passes, 1 otherwise.
"""

import sys
from collections import deque

import adventure


def referenced_nodes(node):
    """All node ids a single node can lead to."""
    targets = []
    for choice in node.get("choices", []):
        targets.append(choice["next"])
        if choice.get("alt_next"):
            targets.append(choice["alt_next"])
    return targets


def reachable_from(start):
    seen = set()
    queue = deque([start])
    while queue:
        current = queue.popleft()
        if current in seen:
            continue
        seen.add(current)
        queue.extend(referenced_nodes(adventure.NODES[current]))
    return seen


def nodes_that_reach_an_ending():
    """Reverse reachability: every node from which an ending is reachable."""
    endings = {nid for nid, n in adventure.NODES.items() if "ending" in n}
    can_reach = set(endings)
    changed = True
    while changed:
        changed = False
        for nid, node in adventure.NODES.items():
            if nid not in can_reach and any(
                t in can_reach for t in referenced_nodes(node)
            ):
                can_reach.add(nid)
                changed = True
    return can_reach


def has_cycle():
    """Detect any cycle in the story graph (iterative DFS, 3 colors)."""
    WHITE, GRAY, BLACK = 0, 1, 2
    color = {nid: WHITE for nid in adventure.NODES}
    for root in adventure.NODES:
        if color[root] != WHITE:
            continue
        stack = [(root, iter(referenced_nodes(adventure.NODES[root])))]
        color[root] = GRAY
        while stack:
            nid, it = stack[-1]
            advanced = False
            for target in it:
                if color[target] == GRAY:
                    return True
                if color[target] == WHITE:
                    color[target] = GRAY
                    stack.append(
                        (target, iter(referenced_nodes(adventure.NODES[target])))
                    )
                    advanced = True
                    break
            if not advanced:
                color[nid] = BLACK
                stack.pop()
    return False


def check_all_references_resolve():
    for nid, node in adventure.NODES.items():
        for target in referenced_nodes(node):
            assert target in adventure.NODES, (
                "node %r references missing node %r" % (nid, target)
            )


def check_story_size():
    decision_nodes = [n for n in adventure.NODES.values() if n.get("choices")]
    endings = [n for n in adventure.NODES.values() if "ending" in n]
    assert len(decision_nodes) >= 12, (
        "expected at least 12 decision nodes, found %d" % len(decision_nodes)
    )
    assert len(endings) >= 3, "expected at least 3 endings, found %d" % len(endings)
    labels = {n["ending"] for n in endings}
    assert "best" in labels, "no 'best' ending found"


def check_every_node_reachable():
    seen = reachable_from(adventure.START_NODE)
    missing = set(adventure.NODES) - seen
    assert not missing, "unreachable nodes: %s" % sorted(missing)


def check_every_path_terminates():
    can_reach = nodes_that_reach_an_ending()
    stuck = set(adventure.NODES) - can_reach
    assert not stuck, "nodes that cannot reach an ending: %s" % sorted(stuck)
    assert not has_cycle(), "story graph contains a cycle"


def check_engine_mechanics():
    player = adventure.Player()
    locked = {"text": "x", "next": "start", "requires_item": "coffee"}
    assert not adventure.choice_available(locked, player)
    player.inventory.add("coffee")
    assert adventure.choice_available(locked, player)

    gated = {
        "text": "y",
        "next": "ending_good",
        "alt_next": "ending_best",
        "alt_min_score": 6,
        "score": 5,
    }
    assert adventure.apply_choice(gated, player) == "ending_good"
    assert adventure.apply_choice(gated, player) == "ending_best"
    assert player.score == 10


CHECKS = [
    ("all node references resolve", check_all_references_resolve),
    ("story size: >=12 decision nodes, >=3 endings, one best", check_story_size),
    ("every node reachable from start", check_every_node_reachable),
    ("every path terminates (ending reachable, no cycles)", check_every_path_terminates),
    ("engine: item gating and score-gated endings", check_engine_mechanics),
]


def main():
    failures = 0
    for name, fn in CHECKS:
        try:
            fn()
        except AssertionError as exc:
            failures += 1
            print("FAIL: %s\n      %s" % (name, exc))
        else:
            print("PASS: %s" % name)
    print("\n%d/%d checks passed" % (len(CHECKS) - failures, len(CHECKS)))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
