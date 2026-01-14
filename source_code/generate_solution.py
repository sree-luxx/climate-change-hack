import pandas as pd

def save_solution(decisions):
    df = pd.DataFrame(decisions)
    df.rename(columns={"tons": "tons_delivered"}, inplace=True)
    df.to_csv("outputs/solution.csv", index=False)
