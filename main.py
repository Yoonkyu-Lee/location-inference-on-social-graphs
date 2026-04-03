#!/usr/bin/python3

import sys
from logging import debug,warning
from dataset_analysis import parse_homes, parse_friendships, summarize_dataset
from location_inference import (
    run_simple_inference,
    run_iterative_inference,
    calculate_inference_accuracy,
)

if __name__ == "__main__":
    if len(sys.argv) != 4 or (sys.argv[1] != "stats" and sys.argv[1] != "infer"):
        print("Usage: {0} <stats|infer> <homes.txt> <friends.txt>".format(sys.argv[0]))
        exit(1)
    User_dict = parse_homes(sys.argv[2])
    debug("{0} users processed.".format(len(User_dict)))
    parse_friendships(sys.argv[3], User_dict)
    if sys.argv[1] == 'stats':
        u_cnt, u_noloc_cnt, u_noloc_nofnds_cnt, p_b, p_u1, p_u2 = summarize_dataset(User_dict)
        print("User_Count:{0}".format(int(u_cnt)))
        print("User_NoLocation_Count:{0}".format(int(u_noloc_cnt)))
        print("User_NoLocationNorFriends_Count:{0}".format(int(u_noloc_nofnds_cnt)))
        print("Accuracy_Baseline:{0:.2f}".format(float(p_b)))
        print("Accuracy_UpperBound_Connected:{0:.2f}".format(float(p_u1)))
        print("Accuracy_UpperBound_SharedNeighbor:{0:.2f}".format(float(p_u2)))
    elif sys.argv[1] == 'infer':
        User_dict_simpl_inf = run_simple_inference(User_dict)
        User_dict_imprv_inf = run_iterative_inference(User_dict)
        if len(User_dict_simpl_inf) == len(User_dict):
            actual_acc_simpl = calculate_inference_accuracy(User_dict, User_dict_simpl_inf)
            print("Actual_Accuracy_Simple:{0:.2f}".format(actual_acc_simpl))
        else: warning("simple inferred dict length is not matching ground truth.")

        if len(User_dict_imprv_inf) == len(User_dict):
            actual_acc_imprv = calculate_inference_accuracy(User_dict, User_dict_imprv_inf)
            print("Actual_Accuracy_Improved:{0:.2f}".format(actual_acc_imprv))
        else: warning("improved inferred dict length is not matching ground truth.")
    else:
        print("Unrecognized option.")
        exit(1)
