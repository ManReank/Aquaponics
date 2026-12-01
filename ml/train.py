
import os
import json
import joblib

from sklearn.ensemble import RandomForestRegressor

FEATURES = [
    'water_temp_lag_0',
    'water_temp_lag_1',
    'water_pH_lag_0',
    'water_pH_lag_1',
    'water_temp_mean_5',
    'water_temp_mean_15',
    'water_temp_mean_30',
    'water_pH_mean_5',
    'water_pH_mean_15',
    'water_pH_mean_30',
    'water_pH_std_15',
    'minute_of_hour',
    'hour'
]

TARGETS = [
    'target_water_temp',
    'target_water_pH'
]

def train_model(X_train, y_train, output_dir='ml'):

    os.makedirs(output_dir, exist_ok=True)

    model = RandomForestRegressor(
        n_estimators=200,
        max_depth=None,
        min_samples_split=2,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    )

    model.fit(X_train[FEATURES], y_train[TARGETS])

    joblib.dump(
        model,
        os.path.join(output_dir, 'model.joblib')
    )

    metadata = {
        'model_name': 'aquaponics_random_forest',
        'model_version': '1.0.0',
        'algorithm': 'RandomForestRegressor',
        'features': FEATURES,
        'targets': ['water_temp', 'water_pH'],
        'sampling_interval': '1 minute',
        'forecast_horizon_minutes': 60,
        'forecast_method': 'direct',
        'preprocessing': 'median_per_1_minute',
        'n_estimators': 200,
        'random_state': 42
    }

    with open(os.path.join(output_dir, 'metadata.json'), 'w') as f:
        json.dump(metadata, f, indent=4)

    return model
