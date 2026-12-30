import re
import pandas as pd

def first_dataset():
    pd.set_option('display.max_columns', None)
    pd.set_option('display.width', None)

    fighters = pd.read_csv("data/raw/fighter_stats.csv")
    large = pd.read_csv("data/raw/large_dataset.csv")
    medium = pd.read_csv("data/raw/medium_dataset.csv")

    print(fighters.info())
    print(fighters.head())
    print(large.info())
    print(medium.info())

    bad = medium.loc[medium["event"].str.contains("Team Joanna"), "event"].iloc[0]
    good = large.loc[large["event_name"].str.contains("Team Joanna"), "event_name"].iloc[0]

    medium["event"] = medium["event"].replace(bad, good)
    medium = medium.dropna(subset=["date"])

    for df in (large, medium):
        df["pair"] = ["|".join(sorted(p)) for p in zip(df["r_fighter"], df["b_fighter"])]

    full_dataset = medium.merge(large, left_on=["event", "pair"], right_on=["event_name", "pair"], how="left", suffixes=("", "_1"), indicator=True,)
    full_dataset["date"] = pd.to_datetime(full_dataset["date"], format="%m/%d/%Y")
    full_dataset = full_dataset.sort_values("date").reset_index(drop=True)

    fighters = fighters.dropna(subset=["name"])

    # Full name, for precision
    full_dataset.loc[(full_dataset["r_fighter_1"] == "Bruno Silva") & (full_dataset["r_height"] > 170), "r_fighter_1"] = "Bruno Arruda da Silva"
    full_dataset.loc[(full_dataset["b_fighter_1"] == "Bruno Silva") & (full_dataset["b_height"] > 170), "b_fighter_1"] = "Bruno Arruda da Silva"

    fighters.loc[(fighters["name"] == "Bruno Silva") & (fighters["height"] > 170), "name"] = "Bruno Arruda da Silva"

    full_dataset.loc[(full_dataset["r_fighter_1"] == "Bruno Silva") & (full_dataset["r_height"] < 170), "r_fighter_1"] = "Bruno Gustavo da Silva"
    full_dataset.loc[(full_dataset["b_fighter_1"] == "Bruno Silva") & (full_dataset["b_height"] < 170), "b_fighter_1"] = "Bruno Gustavo da Silva"

    fighters.loc[(fighters["name"] == "Bruno Silva") & (fighters["height"] < 170), "name"] = "Bruno Gustavo da Silva"

    # Removing duplicates
    fighters = fighters.drop(fighters[(fighters["name"] == "Edward Faaloloto") & (fighters["height"] > 180)].index)
    fighters = fighters.drop(fighters[(fighters["name"] == "Felix Lee Mitchell") & (fighters["height"] > 183)].index)
    fighters = fighters.drop(fighters[(fighters["name"] == "Jack Nilson") & (fighters["height"] > 181)].index)
    fighters = fighters.drop(fighters[(fighters["name"] == "Sam Fulton") & (fighters["height"] > 179)].index)

    red = full_dataset[["r_fighter_1", "r_age"]].rename(columns={"r_fighter_1": "name", "r_age": "age"})
    blue = full_dataset[["b_fighter_1", "b_age"]].rename(columns={"b_fighter_1": "name", "b_age": "age"})
    ages_from_fights = pd.concat([red, blue]).dropna().drop_duplicates("name").set_index("name")["age"]

    fighters["age"] = fighters["age"].fillna(fighters["name"].map(ages_from_fights))

    dataset_date = pd.Timestamp("2024-03-23")
    fighters["date_of_birth_est"] = dataset_date - pd.to_timedelta((fighters["age"] + 0.5) * 365.25, unit="D")

    fighters = fighters.drop(columns=["wins", "losses", "age", "SLpM", "sig_str_acc", "SApM", "str_def", "td_acc", "td_avg", "td_def", "sub_avg"])

    # Adding missing fighters
    fighters.loc[len(fighters)] = ["Alfonso Alcarez", 161.0, 69.0, 160.0, "Orthodox", pd.Timestamp("1970-06-10")]
    fighters.loc[len(fighters)] = ["CJ Fernandes", 183.0, 69.0, 180.0, "Orthodox", pd.Timestamp("1977-11-13")]
    fighters.loc[len(fighters)] = ["DeAnna Bennett", 163.0, 57.0, 160.0, "Orthodox", pd.Timestamp("1984-11-18")]

    full_dataset["r_fighter"] = full_dataset["r_fighter_1"].fillna(full_dataset["r_fighter"])
    full_dataset["b_fighter"] = full_dataset["b_fighter_1"].fillna(full_dataset["b_fighter"])

    full_dataset = full_dataset[[
        "event", "date", "location", "r_fighter", "b_fighter", "winner", "weight_class", "is_title_bout", "gender", "method", "finish_round", "total_rounds",
        "time_sec", "r_kd", "r_sig_str", "r_sig_str_att", "r_sig_str_acc", "r_str", "r_str_att", "r_str_acc", "r_td", "r_td_att", "r_td_acc", "r_sub_att", "r_rev",
        "r_ctrl_sec", "b_kd", "b_sig_str", "b_sig_str_att", "b_sig_str_acc", "b_str", "b_str_att", "b_str_acc", "b_td", "b_td_att", "b_td_acc", "b_sub_att", 
        "b_rev", "b_rev", "b_ctrl_sec"
    ]]

    full_dataset.info(verbose=True, show_counts=True)
    print(full_dataset.head())
    fighters.info()
    print(fighters.head())
    print()
    names = set(full_dataset["r_fighter"]) | set(full_dataset["b_fighter"])
    print(len(names - set(fighters["name"])))
    print(fighters["name"].duplicated().sum())
    print(fighters[fighters["name"].duplicated(keep=False)].sort_values("name"))

    def show_details(name):
        print(fighters.loc[fighters["name"] == name])
        print(full_dataset.loc[(full_dataset["r_fighter"] == name) | (full_dataset["b_fighter"] == name)])

    show_details("Israel Adesanya")

def feet_to_cm(height):
    if pd.isna(height):
        return pd.NA
    
    match = re.match(r"(\d+)'\s*(\d+)", str(height))

    if match:
        feet = int(match.group(1))
        inches = int(match.group(2))
        return round((feet * 12 + inches) * 2.54, 2)

    return pd.NA

def second_dataset():
    pd.set_option('display.max_columns', None)
    pd.set_option('display.width', None)

    master = pd.read_csv("data/raw/UFC19942026/master.csv")
    fight = pd.read_csv("data/raw/UFC19942026/fight.csv")
    fighter = pd.read_csv("data/raw/UFC19942026/fighter.csv")

    master = master[[
        "event_name", "event_date", "event_location", "weight_class", "title_fight", "r_fighter_id", "b_fighter_id", "winner_id", "method", "finish_round",
        "finish_time", "time_format", 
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

    show_details("Yves Jabouin")
    show_details("Tom Aspinall")
    show_details("Alex Pereira")
    show_details("Brock Lesnar")
    show_details("Alistair Overeem")

    print(set(master["weight_class"]))
    print(len(set(master["weight_class"])))

second_dataset()
