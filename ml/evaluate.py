
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

import numpy as np


def evaluate_model(model, X_test, y_test):

    predictions = model.predict(X_test)

    results = {}

    for i, target in enumerate(["water_temp", "water_pH"]):

        actual = y_test.iloc[:, i]
        predicted = predictions[:, i]

        mae = mean_absolute_error(actual, predicted)
        mse = mean_squared_error(actual, predicted)
        rmse = np.sqrt(mse)
        r2 = r2_score(actual, predicted)

        results[target] = {
            "MAE": float(mae),
            "MSE": float(mse),
            "RMSE": float(rmse),
            "R2": float(r2)
        }

        print(f"\nEvaluasi {target}")
        print("MAE :", round(mae, 4))
        print("MSE :", round(mse, 4))
        print("RMSE:", round(rmse, 4))
        print("R2  :", round(r2, 4))

    return results
