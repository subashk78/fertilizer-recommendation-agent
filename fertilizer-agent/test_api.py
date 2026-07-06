# Test the recommendation engine locally
import json
import sys
sys.path.insert(0, 'backend/api')
from recommend import calculate_recommendation

# Test case: Rice on loamy soil
test_data = {
    "crop_type": "rice",
    "soil_type": "loamy",
    "nitrogen": 30.0,
    "phosphorus": 25.0,
    "potassium": 40.0,
    "ph_level": 5.8,
    "rainfall": 1500,
    "temperature": 30.0,
    "field_area": 2.5,
    "growth_stage": "seedling"
}

result = calculate_recommendation(test_data)
print(json.dumps(result, indent=2))
