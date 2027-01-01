import re
import pandas as pd

def feet_to_cm(height):
    if pd.isna(height):
        return pd.NA
    
    match = re.match(r"(\d+)'\s*(\d+)", str(height))

    if match:
        feet = int(match.group(1))
        inches = int(match.group(2))
        return round((feet * 12 + inches) * 2.54, 2)

    return pd.NA

def min_to_sec(time):
    if pd.isna(time):
        return pd.NA

    match = re.match(r"^(\d+):(\d{1,2})$", str(time).strip())

    if match:
        minutes = int(match.group(1))
        seconds = int(match.group(2))

        if seconds >= 60:
            return pd.NA

        return minutes * 60 + seconds
    
    return pd.NA

def standard_weight_class(weight_class):
    if pd.isna(weight_class):
        return pd.NA
    
    classes = [
        ["Strawweight", "115 lbs"], 
        ["Women's Flyweight", "Women's 125 lbs"], 
        ["Women's Bantamweight", "Women's 135 lbs"], 
        ["Women's Featherweight", "Women's 145 lbs"], 
        ["Flyweight", "125 lbs"], 
        ["Bantamweight", "135 lbs"], 
        ["Featherweight", "145 lbs"], 
        ["Lightweight", "155 lbs"], 
        ["Welterweight", "170 lbs"],
        ["Middleweight", "185 lbs"], 
        ["Light Heavyweight", "205 lbs"], 
        ["Super Heavyweight", "Super Heavyweight"], 
        ["Heavyweight", "265 lbs"],
        ["Open Weight", "Open Weight"]
    ]

    for c in classes:
        if (c[0] in weight_class) or (c[1] in weight_class):
            return c[0]

    return pd.NA

def dataset_processing():

    def show_details(name):
        print("--------------------------------------------------------------------------------------------------")
        f_id = fighter.loc[(fighter["fighter_name"] == name) , "fighter_id"].iloc[0]
        print(fighter.loc[fighter["fighter_id"] == f_id])    
        print("--------------------------------------------------------------------------------------------------")
    
        matches = master.loc[(master["r_fighter_id"] == f_id) | (master["b_fighter_id"] == f_id)].copy()
        fighter_names = fighter.set_index("fighter_id")["fighter_name"]

        matches["r_fighter_id"] = matches["r_fighter_id"].map(fighter_names)
        matches["b_fighter_id"] = matches["b_fighter_id"].map(fighter_names)
        matches["winner_id"] = matches["winner_id"].map(fighter_names)
        matches = matches.sort_values("event_date").reset_index(drop=False)
        print(matches)
        print("--------------------------------------------------------------------------------------------------")

    pd.set_option('display.max_columns', None)
    pd.set_option('display.width', None)

    master = pd.read_csv("data/raw/master.csv")
    fighter = pd.read_csv("data/raw/fighter.csv")

    master["str_weight_class"] = master["weight_class"].apply(standard_weight_class)
    master["finish_time_sec"] = master["finish_time"].apply(min_to_sec)

    master = master[[
        "event_name", "event_date", "event_location", "str_weight_class", "weight_class", "title_fight", "r_fighter_id", "b_fighter_id", "winner_id", "method", "finish_round",
        "finish_time_sec", 
        "r_total_kd", "r_total_sig_landed", "r_total_sig_atmp", "r_total_total_str_landed", "r_total_total_str_atmp", 
        "r_total_td_success", "r_total_td_atmp", "r_total_sub_att", "r_total_rev", "r_total_sig_str_landed_head", "r_total_sig_str_atmp_head",
        "r_total_sig_str_landed_body", "r_total_sig_str_atmp_body", "r_total_sig_str_landed_leg", "r_total_sig_str_atmp_leg", "r_total_sig_str_landed_distance",
        "r_total_sig_str_atmp_distance", "r_total_sig_str_landed_clinch", "r_total_sig_str_atmp_clinch", "r_total_sig_str_landed_ground", "r_total_sig_str_atmp_ground",
        "r_total_ctrl_seconds", 
        "b_total_kd", "b_total_sig_landed", "b_total_sig_atmp", "b_total_total_str_landed", "b_total_total_str_atmp", 
        "b_total_td_success", "b_total_td_atmp", "b_total_sub_att", "b_total_rev", "b_total_sig_str_landed_head", "b_total_sig_str_atmp_head",
        "b_total_sig_str_landed_body", "b_total_sig_str_atmp_body", "b_total_sig_str_landed_leg", "b_total_sig_str_atmp_leg", "b_total_sig_str_landed_distance",
        "b_total_sig_str_atmp_distance", "b_total_sig_str_landed_clinch", "b_total_sig_str_atmp_clinch", "b_total_sig_str_landed_ground", "b_total_sig_str_atmp_ground",
        "b_total_ctrl_seconds"
    ]]
    
    fighter["height_cm"] = fighter["height"].apply(feet_to_cm)
    fighter["weight_kg"] = fighter["weight_lbs"].apply(lambda x: x * 0.45 if pd.notna(x) else pd.NA)
    fighter["reach_cm"] = fighter["reach_inches"].apply(lambda x: x * 2.54 if pd.notna(x) else pd.NA)

    fighter = fighter[[
        "fighter_id", "fighter_name", "height_cm", "weight_kg", "reach_cm", "stance", "dob"
    ]]

    master.info()
    print(master.shape)
    print(master.head())

    exclude = ["event_name", "event_date", "event_location", "weight_class", "title_fight", "method", "finish_round", "finish_time", "time_format"]
    columns = master.columns.difference(exclude)
    master[columns] = master[columns].replace(0, pd.NA)

    fighter.info()
    print(fighter.shape)
    print(fighter.head())

    ids = set(master["r_fighter_id"]) | set(master["b_fighter_id"])
    print(len(ids - set(fighter["fighter_id"])))

    fighter.to_csv("data/processed/fighter.csv", index=False)
    master.to_csv("data/processed/fightes.csv", index=False)

dataset_processing()
