import json
import random
from datetime import date
from pathlib import Path


DATA_FILE = Path(__file__).with_name("meetup_data.json")


def load_data():
    if not DATA_FILE.exists():
        return {"people": [], "history": []}
    with DATA_FILE.open("r", encoding="utf-8") as file:
        return json.load(file)


def save_data(data):
    with DATA_FILE.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)


def get_person_key(pair):
    return tuple(sorted(pair))


def all_possible_pairs(people):
    pairs = []
    for i in range(len(people)):
        for j in range(i + 1, len(people)):
            pairs.append((people[i], people[j]))
    return pairs


def get_pair_last_met(history):
    pair_last_met = {}
    for event in history:
        for pair in event.get("pairs", []):
            key = get_person_key(pair)
            pair_last_met[key] = event.get("date", "")
    return pair_last_met


def generate_pairings(data):
    people = sorted(set(data["people"]))
    if len(people) < 2:
        return [], None

    shuffled = people[:]
    random.shuffle(shuffled)
    history = data.get("history", [])
    last_met = get_pair_last_met(history)

    # Prioritize pairings that happened least recently (or never).
    # We use ISO dates so string sorting is chronological.
    candidate_pairs = all_possible_pairs(shuffled)
    candidate_pairs.sort(key=lambda pair: last_met.get(get_person_key(pair), "0000-00-00"))

    used = set()
    selected = []
    for pair in candidate_pairs:
        p1, p2 = pair
        if p1 in used or p2 in used:
            continue
        selected.append([p1, p2])
        used.add(p1)
        used.add(p2)

    remaining = [person for person in shuffled if person not in used]
    if remaining:
        odd_person = remaining[0]
        best_group_index = 0
        best_score = None
        for index, group in enumerate(selected):
            d1 = last_met.get(get_person_key((odd_person, group[0])), "0000-00-00")
            d2 = last_met.get(get_person_key((odd_person, group[1])), "0000-00-00")
            score = (max(d1, d2), d1, d2)
            if best_score is None or score < best_score:
                best_score = score
                best_group_index = index
        selected[best_group_index].append(odd_person)
    return selected, None


def list_people(data):
    if not data["people"]:
        print("No people added yet.")
        return
    print("\nPeople:")
    for index, person in enumerate(sorted(data["people"]), 1):
        print(f"{index}. {person}")


def add_person(data):
    name = input("Enter name: ").strip()
    if not name:
        print("Name cannot be empty.")
        return
    if name in data["people"]:
        print(f"{name} is already in the list.")
        return
    data["people"].append(name)
    save_data(data)
    print(f"Added {name}.")


def remove_person(data):
    name = input("Enter name to remove: ").strip()
    if name not in data["people"]:
        print(f"{name} not found.")
        return
    data["people"].remove(name)
    save_data(data)
    print(f"Removed {name}.")


def show_history(data):
    history = data.get("history", [])
    if not history:
        print("No meetup history yet.")
        return

    print("\nMeetup History:")
    for event in history:
        pairs_text = ", ".join([" & ".join(group) for group in event.get("pairs", [])])
        leftover = event.get("leftover")
        if leftover:
            pairs_text += f" | Leftover: {leftover}"
        print(f"- {event.get('date', 'unknown-date')}: {pairs_text}")


def run_meetup(data):
    pairs, leftover = generate_pairings(data)
    if not pairs and not leftover:
        print("Add at least two people to generate pairings.")
        return

    print("\nSuggested Pairings:")
    for group in pairs:
        print(f"- {' + '.join(group)}")
    if leftover:
        print(f"- {leftover} has no partner this round (odd number of people).")

    confirm = input("Save this meetup to history? (y/n): ").strip().lower()
    if confirm != "y":
        print("Meetup not saved.")
        return

    data.setdefault("history", []).append(
        {
            "date": str(date.today()),
            "pairs": pairs,
            "leftover": leftover,
        }
    )
    save_data(data)
    print("Meetup saved.")


def print_menu():
    print("\n=== 1:1 Meetup Organizer ===")
    print("1. List people")
    print("2. Add person")
    print("3. Remove person")
    print("4. Generate and save meetup pairings")
    print("5. View meetup history")
    print("6. Exit")


def main():
    data = load_data()
    while True:
        print_menu()
        choice = input("Select an option: ").strip()

        if choice == "1":
            list_people(data)
        elif choice == "2":
            add_person(data)
        elif choice == "3":
            remove_person(data)
        elif choice == "4":
            run_meetup(data)
        elif choice == "5":
            show_history(data)
        elif choice == "6":
            print("Goodbye.")
            break
        else:
            print("Invalid option. Please choose 1-6.")


if __name__ == "__main__":
    main()
