import json
import math
from http.server import BaseHTTPRequestHandler

# Crop nutrient requirements database
CROP_NEEDS = {
    "rice": {"n": 100, "p": 50, "k": 50, "ph_min": 5.5, "ph_max": 6.5, 
             "desc": "Rice requires high nitrogen for vegetative growth and tillering."},
    "wheat": {"n": 120, "p": 60, "k": 40, "ph_min": 6.0, "ph_max": 7.0,
              "desc": "Wheat needs balanced NPK with emphasis on nitrogen for grain development."},
    "maize": {"n": 150, "p": 60, "k": 60, "ph_min": 5.8, "ph_max": 7.0,
              "desc": "Maize is a heavy feeder requiring high nitrogen and potassium."},
    "cotton": {"n": 100, "p": 50, "k": 80, "ph_min": 6.0, "ph_max": 7.5,
               "desc": "Cotton needs high potassium for fiber quality and nitrogen for vegetative growth."},
    "sugarcane": {"n": 200, "p": 80, "k": 150, "ph_min": 6.0, "ph_max": 7.5,
                  "desc": "Sugarcane is a heavy feeder requiring very high NPK inputs."},
    "tomato": {"n": 80, "p": 60, "k": 100, "ph_min": 6.0, "ph_max": 6.8,
               "desc": "Tomatoes need high potassium for fruit development and moderate nitrogen."},
    "potato": {"n": 120, "p": 80, "k": 150, "ph_min": 5.0, "ph_max": 6.5,
               "desc": "Potatoes require high potassium for tuber development and phosphorus for root growth."},
    "onion": {"n": 100, "p": 50, "k": 80, "ph_min": 6.0, "ph_max": 7.0,
              "desc": "Onions need high nitrogen for leaf growth and potassium for bulb development."},
    "carrot": {"n": 80, "p": 60, "k": 120, "ph_min": 5.5, "ph_max": 7.0,
               "desc": "Carrots need high potassium for root development and moderate phosphorus."},
    "soybean": {"n": 40, "p": 60, "k": 60, "ph_min": 6.0, "ph_max": 7.0,
                "desc": "Soybeans fix nitrogen but need phosphorus and potassium for pod development."},
    "groundnut": {"n": 30, "p": 50, "k": 50, "ph_min": 6.0, "ph_max": 7.0,
                  "desc": "Groundnuts fix nitrogen but require phosphorus for pod filling."},
    "banana": {"n": 200, "p": 80, "k": 300, "ph_min": 5.5, "ph_max": 7.0,
               "desc": "Bananas are heavy potassium feeders requiring very high K inputs."},
    "grapes": {"n": 80, "p": 60, "k": 120, "ph_min": 6.0, "ph_max": 7.0,
               "desc": "Grapes need balanced nutrition with emphasis on potassium for sugar content."},
    "apple": {"n": 100, "p": 60, "k": 120, "ph_min": 6.0, "ph_max": 7.0,
              "desc": "Apple trees need potassium for fruit quality and nitrogen for shoot growth."},
    "coffee": {"n": 150, "p": 60, "k": 150, "ph_min": 5.5, "ph_max": 6.5,
               "desc": "Coffee requires high nitrogen and potassium for bean development."}
}

FERTILIZER_DB = {
    "urea": {"name": "Urea (46% N)", "type": "Nitrogen Fertilizer", "npk": "46-0-0", "cost_per_kg": 15,
             "desc": "Highest nitrogen concentration fertilizer. Ideal for correcting nitrogen deficiency."},
    "dap": {"name": "DAP (18-46-0)", "type": "NPK Fertilizer", "npk": "18-46-0", "cost_per_kg": 28,
            "desc": "Diammonium phosphate provides both nitrogen and high phosphorus."},
    "ssp": {"name": "Single Super Phosphate (SSP)", "type": "Phosphorus Fertilizer", "npk": "0-16-0", "cost_per_kg": 18,
            "desc": "Most cost-effective phosphorus source for root development."},
    "mop": {"name": "Muriate of Potash (MOP)", "type": "Potassium Fertilizer", "npk": "0-0-60", "cost_per_kg": 22,
            "desc": "Provides 60% K₂O, essential for fruit quality and disease resistance."},
    "npk_20_20_20": {"name": "NPK 20-20-20", "type": "Complete Fertilizer", "npk": "20-20-20", "cost_per_kg": 35,
                     "desc": "Balanced NPK ratio for overall crop development."},
    "npk_17_17_17": {"name": "NPK 17-17-17", "type": "Complete Fertilizer", "npk": "17-17-17", "cost_per_kg": 32,
                     "desc": "Equal NPK ratio suitable for most crops."},
    "calcium_nitrate": {"name": "Calcium Nitrate", "type": "Nitrogen + Calcium", "npk": "15.5-0-0", "cost_per_kg": 40,
                        "desc": "Provides nitrogen and calcium for cell wall development."},
    "sop": {"name": "Sulphate of Potash (SOP)", "type": "Potassium Fertilizer", "npk": "0-0-50", "cost_per_kg": 30,
            "desc": "Chloride-free potassium source, ideal for chloride-sensitive crops."}
}

SOIL_ADJUSTMENTS = {
    "clay": {"n_factor": 0.9, "p_factor": 1.1, "k_factor": 1.0, "desc": "Clay soils retain nutrients well but may have drainage issues."},
    "sandy": {"n_factor": 1.3, "p_factor": 1.2, "k_factor": 1.2, "desc": "Sandy soils drain quickly, requiring more frequent applications."},
    "loamy": {"n_factor": 1.0, "p_factor": 1.0, "k_factor": 1.0, "desc": "Loamy soil is ideal with balanced water and nutrient retention."},
    "silty": {"n_factor": 1.0, "p_factor": 1.1, "k_factor": 0.9, "desc": "Silty soils are fertile but may compact easily."},
    "peaty": {"n_factor": 0.7, "p_factor": 1.3, "k_factor": 1.1, "desc": "Peaty soils are acidic and high in organic matter."},
    "chalky": {"n_factor": 1.1, "p_factor": 1.3, "k_factor": 1.0, "desc": "Chalky soils are alkaline and may lock up micronutrients."},
    "black": {"n_factor": 0.9, "p_factor": 1.0, "k_factor": 0.9, "desc": "Black soils are rich in clay and nutrients."},
    "red": {"n_factor": 1.1, "p_factor": 1.2, "k_factor": 1.1, "desc": "Red soils are well-drained but may be deficient in nitrogen."}
}


def calculate_recommendation(data):
    crop = data.get("crop_type", "rice")
    soil = data.get("soil_type", "loamy")
    n = float(data.get("nitrogen", 0))
    p = float(data.get("phosphorus", 0))
    k = float(data.get("potassium", 0))
    ph = float(data.get("ph_level", 7.0))
    rainfall = float(data.get("rainfall", 1000))
    temp = float(data.get("temperature", 25))
    area = float(data.get("field_area", 1))
    stage = data.get("growth_stage", "seedling")

    needs = CROP_NEEDS.get(crop, CROP_NEEDS["rice"])
    soil_adj = SOIL_ADJUSTMENTS.get(soil, SOIL_ADJUSTMENTS["loamy"])

    # Calculate deficits with soil adjustments
    n_deficit = max(0, needs["n"] * soil_adj["n_factor"] - n)
    p_deficit = max(0, needs["p"] * soil_adj["p_factor"] - p)
    k_deficit = max(0, needs["k"] * soil_adj["k_factor"] - k)

    # Climate adjustments
    if rainfall > 2000:  # High rainfall - leaching risk
        n_deficit *= 1.2
        k_deficit *= 1.1
    elif rainfall < 500:  # Low rainfall
        n_deficit *= 0.9
        k_deficit *= 0.9

    if temp > 35:  # High temperature - increased metabolism
        n_deficit *= 1.1
    elif temp < 15:  # Low temperature
        n_deficit *= 0.8

    # pH adjustment recommendations
    ph_adjustment = ""
    if ph < needs["ph_min"]:
        ph_adjustment = f" Apply agricultural lime at {area * 500:.0f} kg to raise pH from {ph} to optimal range ({needs['ph_min']}-{needs['ph_max']})."
    elif ph > needs["ph_max"]:
        ph_adjustment = f" Apply elemental sulfur at {area * 100:.0f} kg to lower pH from {ph} to optimal range ({needs['ph_min']}-{needs['ph_max']})."

    # Select primary fertilizer based on dominant deficiency
    if n_deficit > p_deficit and n_deficit > k_deficit:
        if p_deficit > 20:
            primary = FERTILIZER_DB["dap"]
        else:
            primary = FERTILIZER_DB["urea"]
    elif p_deficit > n_deficit and p_deficit > k_deficit:
        if n_deficit > 20:
            primary = FERTILIZER_DB["dap"]
        else:
            primary = FERTILIZER_DB["ssp"]
    elif k_deficit > n_deficit and k_deficit > p_deficit:
        if n_deficit > 30:
            primary = FERTILIZER_DB["npk_20_20_20"]
        else:
            primary = FERTILIZER_DB["mop"]
    else:
        primary = FERTILIZER_DB["npk_20_20_20"]

    # Calculate quantity based on deficit and fertilizer composition
    if "46-0-0" in primary["npk"]:
        base_qty = n_deficit / 0.46
    elif "18-46-0" in primary["npk"]:
        base_qty = max(n_deficit / 0.18, p_deficit / 0.46)
    elif "0-16-0" in primary["npk"]:
        base_qty = p_deficit / 0.16
    elif "0-0-60" in primary["npk"]:
        base_qty = k_deficit / 0.60
    elif "20-20-20" in primary["npk"]:
        base_qty = max(n_deficit / 0.20, p_deficit / 0.20, k_deficit / 0.20)
    else:
        base_qty = 50

    quantity = max(10, round(base_qty * area))
    cost = round(quantity * primary["cost_per_kg"])

    # Confidence calculation
    total_deficit = n_deficit + p_deficit + k_deficit
    total_need = needs["n"] + needs["p"] + needs["k"]
    confidence = min(98, max(70, 100 - (total_deficit / total_need) * 30))

    # Growth stage schedules
    schedules = {
        "seedling": [
            {"phase": "Early", "timing": "At planting", "amount": f"{round(quantity * 0.3)} kg", "method": "Basal application mixed with soil"},
            {"phase": "Growth", "timing": f"2-3 weeks after planting", "amount": f"{round(quantity * 0.4)} kg", "method": "Top dressing near root zone"},
            {"phase": "Flowering", "timing": "Before flowering stage", "amount": f"{round(quantity * 0.3)} kg", "method": "Side dressing with irrigation"}
        ],
        "vegetative": [
            {"phase": "Growth", "timing": "Immediate application", "amount": f"{round(quantity * 0.5)} kg", "method": "Broadcast and incorporate into topsoil"},
            {"phase": "Flowering", "timing": "2-3 weeks later", "amount": f"{round(quantity * 0.5)} kg", "method": "Fertigation or top dressing"}
        ],
        "flowering": [
            {"phase": "Flowering", "timing": "Split dose - immediate", "amount": f"{round(quantity * 0.6)} kg", "method": "Fertigation for quick uptake"},
            {"phase": "Harvest", "timing": "2 weeks before harvest", "amount": f"{round(quantity * 0.4)} kg", "method": "Foliar spray for final boost"}
        ],
        "maturity": [
            {"phase": "Harvest", "timing": "Pre-harvest maintenance", "amount": f"{round(quantity * 0.3)} kg", "method": "Light foliar application"},
            {"phase": "Early", "timing": "Post-harvest for next crop", "amount": f"{round(quantity * 0.7)} kg", "method": "Deep placement for next season"}
        ]
    }

    # Soil health status
    def get_status(value, target, tolerance=0.3):
        ratio = value / target if target > 0 else 1
        if ratio >= 1 - tolerance:
            return "Good"
        elif ratio >= 0.5:
            return "Moderate"
        return "Poor"

    def get_ph_status(ph, min_ph, max_ph):
        if min_ph <= ph <= max_ph:
            return "Optimal"
        return "Adjust"

    return {
        "soil_health": {
            "nitrogen": {"value": n, "status": get_status(n, needs["n"]), "target": needs["n"]},
            "phosphorus": {"value": p, "status": get_status(p, needs["p"]), "target": needs["p"]},
            "potassium": {"value": k, "status": get_status(k, needs["k"]), "target": needs["k"]},
            "ph": {"value": ph, "status": get_ph_status(ph, needs["ph_min"], needs["ph_max"]), "target": round((needs["ph_min"] + needs["ph_max"]) / 2, 1)}
        },
        "primary": {
            "name": primary["name"],
            "type": primary["type"],
            "npk": primary["npk"],
            "description": primary["desc"] + " Based on your " + soil.replace("_", " ") + " soil analysis, " + needs["desc"] + ph_adjustment,
            "quantity": f"{quantity} kg",
            "cost": f"₹{cost:,}",
            "confidence": f"{round(confidence)}%",
            "schedule": schedules.get(stage, schedules["seedling"])
        },
        "alternatives": [
            {"name": "Organic Compost", "type": "Organic Alternative", 
             "desc": f"Apply {round(area * 5)}-{round(area * 10)} tons/acre. Improves soil structure, water retention, and provides slow-release nutrients. Best for long-term soil health and sustainable farming."},
            {"name": "Vermicompost", "type": "Bio-Fertilizer",
             "desc": f"Apply {round(area * 2)}-{round(area * 3)} tons/acre. Rich in beneficial microbes, enzymes, and micronutrients. Excellent for organic farming and improving soil biodiversity."},
            {"name": "Green Manure (Legumes)", "type": "Cover Crop",
             "desc": f"Plant {round(area * 15)} kg of leguminous seeds before main season. Fixes {round(area * 50)}-{round(area * 100)} kg nitrogen naturally and improves soil organic matter."}
        ],
        "tips": [
            {"icon": "fa-clock", "title": "Optimal Timing", 
             "text": "Apply fertilizers during early morning (6-9 AM) or late evening (4-6 PM) to minimize nitrogen volatilization and maximize nutrient absorption efficiency."},
            {"icon": "fa-tint", "title": "Water Management", 
             "text": f"Irrigate with {round(area * 25)}-{round(area * 40)} liters/acre after fertilizer application to help nutrients reach the root zone. Avoid over-irrigation to prevent leaching."},
            {"icon": "fa-vial", "title": "Soil Monitoring", 
             "text": "Conduct soil tests every 2-3 years to track nutrient changes. Monitor leaf color - yellowing indicates nitrogen deficiency, purple suggests phosphorus lack."},
            {"icon": "fa-leaf", "title": "Micronutrient Check", 
             "text": "Watch for zinc (interveinal chlorosis), boron (hollow stems), and iron (yellow young leaves) deficiencies. Apply micronutrient foliar sprays if symptoms appear."},
            {"icon": "fa-sun", "title": "Weather Considerations", 
             "text": f"With {rainfall}mm rainfall, split applications are recommended. Avoid application before heavy rain (>25mm) to prevent nutrient loss through runoff."},
            {"icon": "fa-balance-scale", "title": "Balanced Nutrition", 
             "text": "Maintain N:P:K ratio close to crop requirements. Excess nitrogen causes lodging and pest susceptibility. Always follow recommended doses for your specific crop variety."}
        ]
    }


class handler(BaseHTTPRequestHandler):
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

    def do_POST(self):
        try:
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))

            result = calculate_recommendation(data)

            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps(result).encode())
        except Exception as e:
            self.send_response(500)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({"error": str(e)}).encode())

    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps({
            "status": "ok",
            "message": "Fertilizer Recommendation API is running",
            "version": "1.0.0",
            "endpoints": {
                "POST /api/recommend": "Get fertilizer recommendation"
            }
        }).encode())
