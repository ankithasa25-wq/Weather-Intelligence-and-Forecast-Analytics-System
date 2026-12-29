
import pandas as pd
import numpy as np
import xgboost as xgb
import lightgbm as lgb


def train_models(city):
    df = pd.read_csv("data/historical_weather.csv")

    df = df[df["city"].str.lower() == city.lower()].copy()
    df = df.sort_values("timestamp").reset_index(drop=True)

    df["next_temperature"] = df["temperature"].shift(-1)
    df = df.dropna()

    features = [
        "temperature",
        "humidity",
        "pressure",
        "wind_speed",
        "cloudiness"
    ]

    if len(df) < 30:
        print("At least 30 historical records required.")
        return None

    X = df[features]
    y = df["next_temperature"]

    split = int(len(df) * 0.8)

    X_train = X.iloc[:split]
    X_test = X.iloc[split:]

    y_train = y.iloc[:split]
    y_test = y.iloc[split:]

    results = []

    # XGBOOST
    train_data = xgb.DMatrix(X_train, label=y_train)
    test_data = xgb.DMatrix(X_test, label=y_test)

    xgb_model = xgb.train(
        {
            "objective": "reg:squarederror",
            "max_depth": 4,
            "eta": 0.05,
            "verbosity": 0
        },
        train_data,
        num_boost_round=100
    )

    xgb_predictions = xgb_model.predict(test_data)

    results.append({
        "Model": "XGBoost",
        "MAE": np.mean(np.abs(y_test - xgb_predictions)),
        "RMSE": np.sqrt(np.mean((y_test - xgb_predictions) ** 2))
    })

    # LIGHTGBM
    lgb_model = lgb.train(
        {
            "objective": "regression",
            "max_depth": 4,
            "learning_rate": 0.05,
            "verbosity": -1
        },
        lgb.Dataset(X_train, label=y_train),
        num_boost_round=100
    )

    lgb_predictions = lgb_model.predict(X_test)

    results.append({
        "Model": "LightGBM",
        "MAE": np.mean(np.abs(y_test - lgb_predictions)),
        "RMSE": np.sqrt(np.mean((y_test - lgb_predictions) ** 2))
    })

    results_df = pd.DataFrame(results)

    results_df.to_csv(
        f"model_results_{city.replace(' ', '_')}.csv",
        index=False
    )

    print("\nMACHINE LEARNING MODEL RESULTS")
    print(results_df.to_string(index=False))

    return results_df


if __name__ == "__main__":
    city = input("Enter city: ")
    train_models(city)
