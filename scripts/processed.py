import pandas as pd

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

