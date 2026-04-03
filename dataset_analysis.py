import csv

from user import User


def parse_homes(path):
    users = {}
    print(f"Parsing homes.txt from {path}...")

    with open(path) as csv_f:
        lines = list(csv.reader(csv_f))
        total_lines = len(lines)
        print(f"Total lines to process: {total_lines}")

        processed = 0
        with_location = 0
        without_location = 0

        for row in lines:
            # row[0] = userId, row[1] = latitude, row[2] = longitude, row[3] = homeShared
            if len(row) == 4:
                user_id = int(row[0])
                home_lat = float(row[1])
                home_lon = float(row[2])
                home_shared = bool(int(row[3]))
                users[user_id] = User(user_id, home_lat, home_lon, home_shared)
                with_location += 1
            elif len(row) == 1:
                user_id = int(row[0])
                users[user_id] = User(user_id)
                without_location += 1

            processed += 1
            if processed % 10000 == 0:
                print(f"  Processed {processed}/{total_lines} lines...")

    print(f"Homes parsing completed: {with_location} users with location, {without_location} users without location")
    return users


def parse_friendships(path, users):
    print(f"Parsing friends.txt from {path}...")

    with open(path) as csv_f:
        lines = list(csv.reader(csv_f))
        total_lines = len(lines)
        print(f"Total friendship relations to process: {total_lines}")

        processed = 0
        valid_relations = 0
        invalid_relations = 0

        for row in lines:
            # row[0] = userId1, row[1] = userId2
            user1_id = int(row[0])
            user2_id = int(row[1])

            # Add the friendship edge in both directions.
            if user1_id in users and user2_id in users:
                users[user1_id].friends.add(user2_id)
                users[user2_id].friends.add(user1_id)
                valid_relations += 1
            else:
                invalid_relations += 1

            processed += 1
            if processed % 10000 == 0:
                print(f"  Processed {processed}/{total_lines} relations...")

    print(f"Friends parsing completed: {valid_relations} valid relations, {invalid_relations} invalid relations")


def summarize_dataset(users):
    # Return the dataset-level privacy and coverage summary values used by the CLI.
    print("Analyzing dataset statistics...")

    # 1. Total users
    user_count = len(users)
    print(f"1. Total users: {user_count}")

    # 2. Users without a shared or valid home location
    users_without_location = 0
    processed = 0
    for user in users.values():
        if not user.home_shared or not user.latlon_valid():
            users_without_location += 1
        processed += 1
        if processed % 20000 == 0:
            print(f"  Processed {processed}/{user_count} users for location analysis...")

    print(f"2. Users without location: {users_without_location}")

    # 3. Users without a location and without any friends
    users_without_location_or_friends = 0
    processed = 0
    for user in users.values():
        if (not user.home_shared or not user.latlon_valid()) and len(user.friends) == 0:
            users_without_location_or_friends += 1
        processed += 1
        if processed % 20000 == 0:
            print(f"  Processed {processed}/{user_count} users for friends analysis...")

    print(f"3. Users without location and friends: {users_without_location_or_friends}")

    # 4. Baseline accuracy if every hidden location is treated as a miss
    baseline_accuracy = (user_count - users_without_location) / user_count
    print(f"4. Baseline accuracy: {baseline_accuracy:.4f}")

    # 5. Upper bound if only users without any friends are excluded
    upper_bound_connected = (user_count - users_without_location_or_friends) / user_count
    print(f"5. Upper bound accuracy 1: {upper_bound_connected:.4f}")

    # 6. Upper bound if users lack any friend with a shared location
    users_without_shared_friends = 0
    processed = 0
    for user in users.values():
        if not user.home_shared or not user.latlon_valid():
            has_shared_friends = False
            for friend_id in user.friends:
                if users[friend_id].home_shared and users[friend_id].latlon_valid():
                    has_shared_friends = True
                    break
            if not has_shared_friends:
                users_without_shared_friends += 1
        processed += 1
        if processed % 20000 == 0:
            print(f"  Processed {processed}/{user_count} users for shared friends analysis...")

    upper_bound_shared_neighbor = (user_count - users_without_shared_friends) / user_count
    print(f"6. Upper bound accuracy 2: {upper_bound_shared_neighbor:.4f}")

    print("Dataset analysis completed!")
    return (
        user_count,
        users_without_location,
        users_without_location_or_friends,
        baseline_accuracy,
        upper_bound_connected,
        upper_bound_shared_neighbor,
    )
