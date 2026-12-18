import random

def generate_draw(participants, exclusions):
    """
    Finds a valid Secret Santa assignment where no one gets themselves
    and no forbidden pairs (giver -> receiver) are allowed.
    Uses backtracking with randomized order so every draw is unique.
    """
    n = len(participants)
    if n < 2:
        raise ValueError("Need at least 2 participants.")

    remaining = set(participants)
    assignment = {}

    def backtrack(idx):
        if idx == n:
            return True

        giver = participants[idx]
        # Valid candidates: not self, not in exclusions, still available
        forbidden = set(exclusions.get(giver, [])) | {giver}
        candidates = [p for p in remaining if p not in forbidden]
        random.shuffle(candidates)

        for receiver in candidates:
            assignment[giver] = receiver
            remaining.remove(receiver)
            if backtrack(idx + 1):
                return True
            # Undo choice and try next candidate
            remaining.add(receiver)
            del assignment[giver]

        return False

    if not backtrack(0):
        raise ValueError("No valid draw possible with these exclusions.")
    return assignment


def handle_dropout(assignment, dropped_user, exclusions):
    """
    Handles a late dropout WITHOUT re-running the whole draw or
    breaking unaffected pairs.
    """
    if dropped_user not in assignment:
        return assignment

    # Find who was supposed to give to the dropped user (giver -> dropped_user -> receiver)
    giver = next(g for g, r in assignment.items() if r == dropped_user)
    receiver = assignment[dropped_user]

    new_assignment = assignment.copy()
    del new_assignment[dropped_user]

    # Case 1: Direct patch works (giver -> receiver)
    if receiver != giver and receiver not in exclusions.get(giver, []):
        new_assignment[giver] = receiver
        return new_assignment

    # Case 2: Direct patch violates an exclusion -> swap with one safe existing pair
    for other_giver, other_receiver in list(new_assignment.items()):
        if other_giver == giver:
            continue
        can_giver_take_other = (
            other_receiver != giver
            and other_receiver not in exclusions.get(giver, [])
        )
        can_other_take_receiver = (
            receiver != other_giver
            and receiver not in exclusions.get(other_giver, [])
        )
        if can_giver_take_other and can_other_take_receiver:
            new_assignment[giver] = other_receiver
            new_assignment[other_giver] = receiver
            return new_assignment

    raise ValueError("Cannot safely patch dropout; exclusions are too tight.")


if __name__ == "__main__":
    friends = ["Aarav", "Bhavya", "Chirag", "Diya", "Esha"]
    exclusions = {
        "Aarav": ["Bhavya"],   # Aarav cannot draw Bhavya
        "Bhavya": ["Aarav"],   # Bhavya cannot draw Aarav
    }

    draw = generate_draw(friends, exclusions)
    print("Initial Draw:", draw)

    updated = handle_dropout(draw, "Chirag", exclusions)
    print("After Chirag drops out:", updated)