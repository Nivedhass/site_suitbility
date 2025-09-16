# from flask import Flask, request, jsonify
# import joblib
# import numpy as np

# # Load pre-trained slope suitability model
# slope_model = joblib.load("slope_suitability_model.pkl")

# # Default catchment areas by land use (m²)
# DEFAULT_AREAS = {
#     "residential": 2500,
#     "institutional": 5000,
#     "industrial": 8000,
#     "agriculture": 10000,
#     "open": 2000,
#     "default": 1500
# }

# def predict_suitability(input_json):
#     soil = input_json.get("soil", "clay").lower()
#     slope = float(input_json.get("slope", 5))
#     rainfall = float(input_json.get("rainfall", 800))
#     landuse = input_json.get("landuse", "residential").lower()
#     gw_depth = float(input_json.get("gw_depth", 15))
#     contamination = float(input_json.get("contamination", 300))
#     area_m2 = float(input_json.get("area_m2", DEFAULT_AREAS.get(landuse, DEFAULT_AREAS["default"])))

#     # --- Step 1: Slope suitability ---
#     slope_feature = np.array([[slope]])
#     slope_score = slope_model.predict(slope_feature)[0]
#     feasibility = "High for RTRWH" if slope_score > 0.6 else "Moderate potential"

#     # --- Step 2: Structure suggestion ---
#     if soil == "clay":
#         structure = "Trench for clay soil"
#         runoff_coeff, infiltration = 0.8, 0.3
#     elif soil == "sand":
#         structure = "Recharge well for sandy soil"
#         runoff_coeff, infiltration = 0.6, 0.7
#     else:
#         structure = "Percolation pit for mixed soil"
#         runoff_coeff, infiltration = 0.7, 0.5

#     # --- Step 3: Aquifer type ---
#     aquifer = f"Alluvium, depth {gw_depth:.1f} m" if gw_depth < 30 else f"Hard rock aquifer, depth {gw_depth:.1f} m"

#     # --- Step 4: Recharge estimate ---
#     recharge = (rainfall / 1000) * area_m2 * runoff_coeff * infiltration
#     gw_rise = recharge / (area_m2 * 0.8)  # assume specific yield 0.8
#     recharge_str = f"{recharge:.1f} m³/year; ~{gw_rise:.2f} m rise"

#     # --- Step 5: Contamination risk ---
#     if contamination > 1000:
#         risk = "High contamination risk — pretreatment essential"
#     elif contamination > 500:
#         risk = "Moderate contamination — monitor quality"
#     else:
#         risk = "Normal"

#     # --- Step 6: Climate factor ---
#     climate = "2030 projection: 10-20% drop in rainfall — recommend larger pits."

#     return {
#         "Feasibility": feasibility,
#         "Structure": structure,
#         "Aquifer": aquifer,
#         "Recharge": recharge_str,
#         "Risk": risk,
#         "Climate": climate
#     }

# # --------- Flask app ---------
# app = Flask(__name__)

# @app.route("/")
# def home():
#     return "Site Suitability API is running!"

# @app.route("/predict", methods=["POST"])
# def predict():
#     try:
#         data = request.get_json()
#         result = predict_suitability(data)
#         return jsonify(result)
#     except Exception as e:
#         return jsonify({"error": str(e)})

# if __name__ == "__main__":
#     app.run(debug=True)


from flask import Flask, request, jsonify
import joblib
import numpy as np

# Initialize the Flask app
app = Flask(__name__)

# Load pre-trained slope suitability model
slope_model = joblib.load("slope_suitability_model.pkl")

# Default catchment areas by land use (m²) - fallback if roof dimensions not provided
DEFAULT_AREAS = {
    "residential": 2500,
    "institutional": 5000,
    "industrial": 8000,
    "agriculture": 10000,
    "open": 2000,
    "default": 1500
}

def predict_suitability(input_json):
    # Input validation
    required_fields = ["roof_length", "roof_width", "soil", "slope", "rainfall", "landuse", "gw_depth", "contamination"]
    for field in required_fields:
        if field not in input_json:
            raise ValueError(f"Missing required field: {field}")

    # Extract inputs with defaults
    soil = input_json["soil"].lower()
    slope = float(input_json["slope"])
    rainfall = float(input_json["rainfall"])
    landuse = input_json["landuse"].lower()
    gw_depth = float(input_json["gw_depth"])
    contamination = float(input_json["contamination"])
    roof_length = float(input_json["roof_length"])
    roof_width = float(input_json["roof_width"])

    # Validate inputs
    if roof_length <= 0 or roof_width <= 0:
        raise ValueError("Roof length and width must be positive numbers")
    if rainfall < 0:
        raise ValueError("Rainfall must be non-negative")
    if gw_depth < 0:
        raise ValueError("Groundwater depth must be non-negative")
    if contamination < 0:
        raise ValueError("Contamination level must be non-negative")

    # Calculate roof area; fallback to default if invalid
    area_m2 = roof_length * roof_width if roof_length > 0 and roof_width > 0 else DEFAULT_AREAS.get(landuse, DEFAULT_AREAS["default"])

    # --- Step 1: Slope suitability ---
    slope_feature = np.array([[slope]])
    slope_score = slope_model.predict(slope_feature)[0]
    feasibility = "High for RTRWH" if slope_score > 0.6 else "Moderate potential"

    # --- Step 2: Structure suggestion ---
    if soil == "clay":
        structure = "Trench for clay soil"
        runoff_coeff, infiltration_rate = 0.8, 0.3  # Runoff coeff, infiltration (m/day)
    elif soil == "sand":
        structure = "Recharge well for sandy soil"
        runoff_coeff, infiltration_rate = 0.6, 0.7
    else:
        structure = "Percolation pit for mixed soil"
        runoff_coeff, infiltration_rate = 0.7, 0.5

    # --- Step 3: Aquifer type ---
    aquifer = f"Alluvium, depth {gw_depth:.1f} m" if gw_depth < 30 else f"Hard rock aquifer, depth {gw_depth:.1f} m"

    # --- Step 4: Recharge estimate ---
    recharge = (rainfall / 1000) * area_m2 * runoff_coeff * infiltration_rate
    gw_rise = recharge / (area_m2 * 0.8) if area_m2 > 0 else 0  # Assume specific yield 0.8
    recharge_str = f"{recharge:.1f} m³/year; ~{gw_rise:.2f} m rise"

    # --- Step 5: Contamination risk ---
    if contamination > 1000:
        risk = "High contamination risk — pretreatment essential"
    elif contamination > 500:
        risk = "Moderate contamination — monitor quality"
    else:
        risk = "Normal"

    # --- Step 6: Climate factor ---
    climate = "2030 projection: 10-20% drop in rainfall — recommend larger pits."

    # --- Step 7: Structure dimensions ---
    structure_volume = recharge / (365 * infiltration_rate) if infiltration_rate > 0 else 0  # m³ needed
    if structure == "Trench for clay soil":
        width, depth = 1.5, 2.0
        length = structure_volume / (width * depth) if (width * depth) > 0 else 0
        dimensions = f"Trench: {length:.1f}m L × {width}m W × {depth}m D"
    elif structure == "Recharge well for sandy soil":
        diameter, depth = 1.2, gw_depth + 2
        dimensions = f"Shaft: {diameter}m Dia × {depth:.1f}m D"
    else:
        width, depth = 1.5, 2.5
        length = structure_volume / (width * depth) if (width * depth) > 0 else 0
        dimensions = f"Pit: {length:.1f}m L × {width}m W × {depth}m D"

    # --- Step 8: Cost estimation and cost-benefit analysis ---
    base_cost = 20000  # ₹ for basic setup (pipes, filters)
    structure_cost = structure_volume * 7000  # ₹/m³ for pit/trench
    if structure == "Recharge well for sandy soil":
        structure_cost *= 1.5  # Higher cost for shafts
    total_cost = base_cost + structure_cost
    annual_savings = recharge * 50  # ₹50/m³ water value
    payback_years = total_cost / annual_savings if annual_savings > 0 else float('inf')
    cost_benefit = f"Total Cost: ₹{total_cost:.0f}; Annual Savings: ₹{annual_savings:.0f}; Payback: {payback_years:.1f} years"

    # Final JSON output
    return {
        "Feasibility": feasibility,
        "Structure": structure,
        "Aquifer": aquifer,
        "Recharge": recharge_str,
        "Risk": risk,
        "Climate": climate,
        "Dimensions": dimensions,
        "CostBenefit": cost_benefit
    }

@app.route("/")
def home():
    return "Site Suitability API is running!"

@app.route("/predict", methods=["POST"])
def predict():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No input data provided"}), 400
        result = predict_suitability(data)
        return jsonify(result)
    except ValueError as ve:
        return jsonify({"error": str(ve)}), 400
    except Exception as e:
        return jsonify({"error": f"Unexpected error: {str(e)}"}), 500

if __name__ == "__main__":
    app.run(debug=True)