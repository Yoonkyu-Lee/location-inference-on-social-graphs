from user import User
from utils import distance_km


def run_simple_inference(dictUsers):
    # Keep the source dictionary read-only and write inferred values to a copy.
    dictUsersInferred = dict()
    
    print(f"Starting simple inference for {len(dictUsers)} users...")
    total_users = len(dictUsers)
    processed = 0
    inferred = 0
    
    for user_id, user in dictUsers.items():
        # Copy all users
        dictUsersInferred[user_id] = User(user)
        
        # Only infer for users who haven't shared their location
        if not user.home_shared or not user.latlon_valid():
            # Find friends who shared their location
            shared_friends = []
            for friend_id in user.friends:
                friend = dictUsers[friend_id]
                if friend.home_shared and friend.latlon_valid():
                    shared_friends.append((friend.home_lat, friend.home_lon))
            
            # Calculate geographic center point if there are friends who shared
            if shared_friends:
                avg_lat = sum(lat for lat, lon in shared_friends) / len(shared_friends)
                avg_lon = sum(lon for lat, lon in shared_friends) / len(shared_friends)
                dictUsersInferred[user_id].home_lat = avg_lat
                dictUsersInferred[user_id].home_lon = avg_lon
                inferred += 1
        
        processed += 1
        if processed % 10000 == 0:
            print(f"Processed {processed}/{total_users} users, inferred {inferred} locations")
    
    print(f"Simple inference completed: {inferred} locations inferred out of {total_users} users")
    return dictUsersInferred


def run_iterative_inference(dictUsers):
    dictUsersInferred = dict()
    
    print(f"Starting improved inference for {len(dictUsers)} users...")
    total_users = len(dictUsers)
    
    # Step 1: Copy all users
    print("Step 1: Copying all users...")
    for user_id, user in dictUsers.items():
        dictUsersInferred[user_id] = User(user)
    print("Step 1 completed.")
    
    # Step 2: Iterative inference (use previous inference results for next inference)
    max_iterations = 3
    for iteration in range(max_iterations):
        print(f"Step 2: Iteration {iteration + 1}/{max_iterations}")
        processed = 0
        inferred = 0
        
        for user_id, user in dictUsers.items():
            if not user.home_shared or not user.latlon_valid():
                # Find friends who shared location and previously inferred friends
                available_friends = []
                
                for friend_id in user.friends:
                    friend = dictUsers[friend_id]
                    inferred_friend = dictUsersInferred[friend_id]
                    
                    # If original friend shared location
                    if friend.home_shared and friend.latlon_valid():
                        available_friends.append((friend.home_lat, friend.home_lon))
                    # If previously inferred friend has location
                    elif inferred_friend.latlon_valid() and inferred_friend.home_lat != -999:
                        available_friends.append((inferred_friend.home_lat, inferred_friend.home_lon))
                
                # Consider friends of friends (2-hop friends)
                if len(available_friends) < 2:  # If few friends, consider friends of friends
                    for friend_id in user.friends:
                        friend = dictUsers[friend_id]
                        for friend_of_friend_id in friend.friends:
                            if friend_of_friend_id != user_id:  # Exclude self
                                fof = dictUsers[friend_of_friend_id]
                                if fof.home_shared and fof.latlon_valid():
                                    available_friends.append((fof.home_lat, fof.home_lon))
                
                # Calculate weighted center point (higher weight for more friends)
                if available_friends:
                    # Remove duplicates
                    unique_locations = list(set(available_friends))
                    
                    if len(unique_locations) == 1:
                        # If only one location, use it directly
                        dictUsersInferred[user_id].home_lat = unique_locations[0][0]
                        dictUsersInferred[user_id].home_lon = unique_locations[0][1]
                        inferred += 1
                    else:
                        # Clustering: group closest locations together
                        clusters = []
                        for lat, lon in unique_locations:
                            added_to_cluster = False
                            for cluster in clusters:
                                # Consider same cluster if within 50km of cluster center
                                cluster_center_lat = sum(l for l, _ in cluster) / len(cluster)
                                cluster_center_lon = sum(l for _, l in cluster) / len(cluster)
                                if distance_km(lat, lon, cluster_center_lat, cluster_center_lon) < 50:
                                    cluster.append((lat, lon))
                                    added_to_cluster = True
                                    break
                            if not added_to_cluster:
                                clusters.append([(lat, lon)])
                        
                        # Use center point of largest cluster
                        if clusters:
                            largest_cluster = max(clusters, key=len)
                            avg_lat = sum(lat for lat, lon in largest_cluster) / len(largest_cluster)
                            avg_lon = sum(lon for lat, lon in largest_cluster) / len(largest_cluster)
                            dictUsersInferred[user_id].home_lat = avg_lat
                            dictUsersInferred[user_id].home_lon = avg_lon
                            inferred += 1
            
            processed += 1
            if processed % 10000 == 0:
                print(f"  Processed {processed}/{total_users} users, inferred {inferred} locations in this iteration")
        
        print(f"Iteration {iteration + 1} completed: {inferred} locations inferred")
    
    print(f"Improved inference completed!")
    return dictUsersInferred


def calculate_inference_accuracy(truth_dict, inferred_dict):
    # Treat an inference as correct when it lands within 25 km of the ground truth.
    if len(truth_dict) != len(inferred_dict) or len(truth_dict)==0:
        return 0.0
    sum = 0
    for i in truth_dict:
        if truth_dict[i].home_shared:
            sum += 1
        elif truth_dict[i].latlon_valid() and inferred_dict[i].latlon_valid():
            if distance_km(truth_dict[i].home_lat, truth_dict[i].home_lon, inferred_dict[i].home_lat,
                           inferred_dict[i].home_lon) < 25.0:
                sum += 1
    return sum * 1.0 / len(truth_dict)
