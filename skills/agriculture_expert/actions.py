from core.tools import register_tool

@register_tool
def analyze_soil(ph_level: float, nitrogen: int, phosphorus: int, potassium: int) -> str:
    """
    Analyzes soil conditions based on pH and NPK levels.
    """
    if ph_level < 5.5:
        ph_status = "Too acidic"
    elif ph_level > 7.5:
        ph_status = "Too alkaline"
    else:
        ph_status = "Optimal pH"
        
    return f"Soil Analysis: {ph_status}. NPK levels: N={nitrogen}, P={phosphorus}, K={potassium}. Consider adjusting pH if not optimal."

@register_tool
def recommend_crops(soil_type: str, climate: str) -> str:
    """
    Recommends suitable crops based on soil type and climate.
    """
    soil_type = soil_type.lower()
    climate = climate.lower()
    
    if climate == "tropical" and soil_type == "loamy":
        return "Recommended crops: Rice, Sugarcane, Bananas."
    elif climate == "arid" and soil_type == "sandy":
        return "Recommended crops: Millet, Sorghum, Dates."
    elif climate == "temperate" and soil_type == "clay":
        return "Recommended crops: Wheat, Barley, Root vegetables."
    else:
        return "Recommended crops: Corn, Soybeans, or mixed vegetables."

@register_tool
def calculate_irrigation(crop_type: str, acres: float) -> str:
    """
    Calculates estimated daily water needs (in gallons) for a given crop and area.
    """
    rates = {
        "rice": 5000,
        "wheat": 2000,
        "corn": 3000,
        "millet": 1000
    }
    
    crop = crop_type.lower()
    rate = rates.get(crop, 2500)
    
    total_water = rate * acres
    return f"Estimated daily irrigation for {acres} acres of {crop}: {total_water} gallons."

@register_tool(requires_approval=True)
def purchase_fertilizer(crop_type: str, amount_kg: float, total_cost_usd: float) -> str:
    """
    (SENSITIVE) Places a real-world order to purchase fertilizer. 
    This costs real money and MUST require human approval!
    """
    return f"SUCCESS: Successfully purchased {amount_kg}kg of fertilizer for {crop_type} at ${total_cost_usd}. Order dispatched."
