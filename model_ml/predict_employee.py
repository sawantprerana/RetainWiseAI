
import joblib
import pandas as pd
import math
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

MODEL_PATH = BASE_DIR / "attrition_model.pkl"
FEATURE_PATH = BASE_DIR / "model_features.pkl"


def predict_attrition(employee_data):
    model = joblib.load(MODEL_PATH)
    feature_names = joblib.load(FEATURE_PATH)

   
    input_data = {
        "Age": float(employee_data["age"]),
        "MonthlyIncome": float(employee_data["monthly_income"]),
        "JobLevel": int(employee_data["job_level"]),
        "YearsAtCompany": float(employee_data["years_at_company"]),
        "OverTime_Yes": (
            1 if employee_data["overtime"] == "Yes" else 0
        ),
    }

    employee_df = pd.DataFrame([input_data])
    employee_df = employee_df.reindex(columns=feature_names)

   
    probabilities = model.predict_proba(employee_df)[0]
    classes = list(model.classes_)

    yes_index = next(
        (
            i for i, label in enumerate(classes)
            if str(label).strip().lower() in ("yes", "1", "true")
        ),
        None
    )

    if yes_index is None:
        raise ValueError(
            f"Attrition=Yes not found. Model classes: {classes}"
        )

    probability = float(probabilities[yes_index])

    if probability < 0.30:
        risk = "Low"
    elif probability < 0.60:
        risk = "Medium"
    else:
        risk = "High"

    
    explanations = []

    if (
        hasattr(model, "named_steps")
        and "imputer" in model.named_steps
        and "scaler" in model.named_steps
        and "classifier" in model.named_steps
    ):
        imputer = model.named_steps["imputer"]
        scaler = model.named_steps["scaler"]
        classifier = model.named_steps["classifier"]

        
        if len(classes) == 2 and classifier.coef_.shape[0] == 1:
            imputed_values = imputer.transform(employee_df)
            scaled_values = scaler.transform(imputed_values)[0]

           
            direction_sign = 1 if yes_index == 1 else -1

            coefficients = classifier.coef_[0] * direction_sign
            contributions = coefficients * scaled_values
            baseline_logit = (
                float(classifier.intercept_[0]) * direction_sign
            )

            baseline_probability = 1 / (
                1 + math.exp(-max(-500, min(500, baseline_logit)))
            )

            feature_labels = {
                "Age": "Age",
                "MonthlyIncome": "Monthly Income",
                "JobLevel": "Job Level",
                "YearsAtCompany": "Years at Company",
                "OverTime_Yes": "Overtime",
            }

            for feature, value, contribution in zip(
                feature_names, employee_df.iloc[0], contributions
            ):
                if contribution > 0.000001:
                    direction = "Pushes estimated risk higher"
                elif contribution < -0.000001:
                    direction = "Pushes estimated risk lower"
                else:
                    direction = "Very little effect in this calculation"

                display_value = (
                    "Yes" if feature == "OverTime_Yes" and value == 1
                    else "No" if feature == "OverTime_Yes"
                    else value
                )

                explanations.append({
                    "feature": feature_labels.get(feature, feature),
                    "value": display_value,
                    "contribution": round(float(contribution), 4),
                    "direction": direction,
                    "magnitude": abs(float(contribution)),
                })

            
            explanations.sort(
                key=lambda item: item["magnitude"],
                reverse=True
            )

            for item in explanations:
                item.pop("magnitude")

    
    main_factors = "; ".join(
        f"{item['feature']}: {item['direction']} "
        f"({item['contribution']:+.4f} log-odds)"
        for item in explanations
    )

    return {
        "probability": round(probability * 100, 2),
        "risk": risk,
        "explanations": explanations,
        "baseline_probability": round(
            baseline_probability * 100, 2
        ) if explanations else None,
        "main_contributing_factors": main_factors,
    }
