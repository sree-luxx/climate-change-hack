import pandas as pd
import os
from load_data import load_all_data
from daily_dispatch import dispatch_day
from storage_manager import update_storage

def main():
    print("🔄 Loading data...")
    data = load_all_data()
    config = data["config"]

    farms_df = data["farms"]
    stps_df = data["stps"]

    farms = farms_df["farm_id"].tolist()
    dates = pd.date_range("2025-01-01", "2025-12-31")

    default_stp = stps_df.iloc[0]["stp_id"]

    stp_storage = {row["stp_id"]: 0.0 for _, row in stps_df.iterrows()}
    stp_storage_max = {row["stp_id"]: float(row["storage_max_tons"]) for _, row in stps_df.iterrows()}
    stp_daily_output = {row["stp_id"]: float(row["daily_output_tons"]) for _, row in stps_df.iterrows()}

    all_rows = []
    row_id = 0

    total_days = len(dates)

    for day_index, date in enumerate(dates, start=1):
        print(f"📅 Simulating day {day_index}/{total_days}: {date.date()}")

        for stp_id in stp_storage.keys():
            update_storage(
                stp_storage,
                stp_id,
                incoming=stp_daily_output[stp_id],
                outgoing=0.0,
                max_cap=stp_storage_max[stp_id],
            )

        daily_dispatches = dispatch_day(date, data, config)

        by_stp = {}
        for d in daily_dispatches:
            stp_id = d["stp_id"]
            by_stp.setdefault(stp_id, []).append(d)

        for stp_id, dispatches in by_stp.items():
            available = stp_storage[stp_id]
            desired_total = sum(d["tons_delivered"] for d in dispatches)

            if desired_total <= 0 or available <= 0:
                for d in dispatches:
                    d["tons_delivered"] = 0.0
                continue

            if desired_total <= available:
                update_storage(
                    stp_storage,
                    stp_id,
                    incoming=0.0,
                    outgoing=desired_total,
                    max_cap=stp_storage_max[stp_id],
                )
            else:
                scale = available / desired_total
                for d in dispatches:
                    d["tons_delivered"] = d["tons_delivered"] * scale
                update_storage(
                    stp_storage,
                    stp_id,
                    incoming=0.0,
                    outgoing=available,
                    max_cap=stp_storage_max[stp_id],
                )

        dispatch_map = {d["farm_id"]: d for d in daily_dispatches}

        for farm_id in farms:
            if farm_id in dispatch_map:
                d = dispatch_map[farm_id]
                stp_id = d["stp_id"]
                tons = d["tons_delivered"]
            else:
                stp_id = default_stp
                tons = 0.0

            all_rows.append({
                "id": row_id,
                "date": date.strftime("%Y-%m-%d"),
                "stp_id": stp_id,
                "farm_id": farm_id,
                "tons_delivered": round(float(tons), 6)
            })

            row_id += 1

    print("💾 Writing output file...")
    os.makedirs("outputs", exist_ok=True)
    df = pd.DataFrame(all_rows)
    df.to_csv("outputs/solution.csv", index=False)

    print(f"✅ Done! Generated {len(df)} rows → outputs/solution.csv")

if __name__ == "__main__":
    main()
