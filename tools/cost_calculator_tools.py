from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from typing import Optional
from typing import Dict, Union

@tool
def calculate_costs(items: str) -> str:
    """Mock cost calculation tool"""
    return f"Cost estimates for {items}: Budget option: $50-100, Standard: $100-200, Premium: $200-400"

@tool
def calculate_costs_detailed(item_counts: dict, price_catalog: dict) -> str:
    """
    Calculate total cost based on item counts and price catalog
    item_counts example: {"apple": 3, "banana": 2}
    price_catalog example: {"apple": 5, "banana": 2}
    """
    total_cost = 0
    breakdown = []
    
    for item, count in item_counts.items():
        unit_price = price_catalog.get(item, 0)
        item_cost = unit_price * count
        total_cost += item_cost
        breakdown.append(f"{item}: {count} x ${unit_price} = ${item_cost}")
    
    breakdown_str = "\n".join(breakdown)
    return f"Cost breakdown:\n{breakdown_str}\nTotal cost: ${total_cost}"

@tool
def calculate_costs_with_discount(
    item_counts: dict, 
    price_catalog: dict, 
    discount_threshold: float = 100.0, 
    discount_rate: float = 0.1
) -> str:
    """
    Calculate total cost with discount if total exceeds threshold
    
    Args:
        item_counts: Dictionary of items and quantities
        price_catalog: Dictionary of items and unit prices
        discount_threshold: Minimum amount to qualify for discount
        discount_rate: Discount percentage (0.1 = 10%)
    
    Returns:
        Formatted string with cost breakdown and discount info
    """
    total_cost = 0
    breakdown = []
    for item, count in item_counts.items():
        price = price_catalog.get(item, 0)
        item_total = price * count
        breakdown.append(f"{item}: {count} x ${price} = ${item_total}")
        total_cost += item_total

    discount = 0
    if total_cost >= discount_threshold:
        discount = total_cost * discount_rate
        total_cost -= discount
        breakdown.append(f"Discount applied: -${discount:.2f}")

    breakdown_str = "\n".join(breakdown)
    return f"Cost breakdown with discount:\n{breakdown_str}\nTotal cost after discount: ${total_cost:.2f}"

# Enhanced versions with RunnableConfig support
@tool
async def calculate_costs_enhanced(
    items: str,
    config: Optional[RunnableConfig] = None
) -> str:
    """Enhanced cost calculation with config support"""
    
    # Access config for customization
    configurable = config.get("configurable", {}) if config else {}
    currency = configurable.get("currency", "$")
    location_multiplier = configurable.get("location_multiplier", 1.0)
    
    # Base calculations
    base_budget = 75 * location_multiplier
    base_standard = 150 * location_multiplier  
    base_premium = 300 * location_multiplier
    
    return (f"Cost estimates for {items}:\n"
            f"Budget option: {currency}{base_budget:.0f}-{currency}{base_budget*1.3:.0f}\n"
            f"Standard option: {currency}{base_standard:.0f}-{currency}{base_standard*1.3:.0f}\n"
            f"Premium option: {currency}{base_premium:.0f}-{currency}{base_premium*1.3:.0f}")

@tool
async def calculate_costs_detailed_enhanced(
    item_counts: dict,
    price_catalog: dict,
    config: Optional[RunnableConfig] = None
) -> str:
    """Enhanced detailed cost calculation with config support"""
    
    configurable = config.get("configurable", {}) if config else {}
    currency = configurable.get("currency", "$")
    tax_rate = configurable.get("tax_rate", 0.0)
    
    total_cost = 0
    breakdown = []
    
    for item, count in item_counts.items():
        unit_price = price_catalog.get(item, 0)
        item_cost = unit_price * count
        total_cost += item_cost
        breakdown.append(f"{item}: {count} x {currency}{unit_price} = {currency}{item_cost}")
    
    breakdown_str = "\n".join(breakdown)
    
    # Add tax if specified
    if tax_rate > 0:
        tax_amount = total_cost * tax_rate
        total_with_tax = total_cost + tax_amount
        return (f"Cost breakdown:\n{breakdown_str}\n\n"
                f"Subtotal: {currency}{total_cost:.2f}\n"
                f"Tax ({tax_rate*100}%): {currency}{tax_amount:.2f}\n"
                f"Total: {currency}{total_with_tax:.2f}")
    else:
        return f"Cost breakdown:\n{breakdown_str}\nTotal cost: {currency}{total_cost:.2f}"

@tool
def calculate_event_budget(
    event_type: str,
    guest_count: int,
    location: str = "general",
    budget_tier: str = "standard"
) -> str:
    """
    Calculate event budget based on type, guests, and location
    
    Args:
        event_type: wedding, party, conference, etc.
        guest_count: Number of attendees
        location: general, mumbai, delhi, bangalore, etc.
        budget_tier: budget, standard, premium
        
    Returns:
        Detailed budget breakdown
    """
    
    # Base pricing per person by event type
    base_prices = {
        "wedding": {"venue": 200, "catering": 800, "decoration": 150, "photography": 300, "music": 100},
        "party": {"venue": 100, "catering": 500, "decoration": 100, "music": 80},  
        "conference": {"venue": 150, "catering": 300, "av_equipment": 200, "materials": 50},
        "birthday": {"venue": 80, "catering": 400, "decoration": 80, "entertainment": 100}
    }
    
    # Location multipliers
    location_multipliers = {
        "mumbai": 1.5,
        "delhi": 1.3, 
        "bangalore": 1.2,
        "chennai": 1.1,
        "pune": 1.1,
        "general": 1.0
    }
    
    # Budget tier multipliers
    tier_multipliers = {
        "budget": 0.7,
        "standard": 1.0,
        "premium": 1.5
    }
    
    # Get pricing structure
    event_pricing = base_prices.get(event_type.lower(), base_prices["party"])
    location_mult = location_multipliers.get(location.lower(), 1.0)  
    tier_mult = tier_multipliers.get(budget_tier.lower(), 1.0)
    
    # Calculate costs
    breakdown = []
    total_cost = 0
    
    for category, per_person_cost in event_pricing.items():
        if category in ["venue", "photography", "av_equipment"]:
            # Fixed cost items
            category_cost = per_person_cost * location_mult * tier_mult
        else:
            # Per-person cost items
            category_cost = per_person_cost * guest_count * location_mult * tier_mult
            
        total_cost += category_cost
        breakdown.append(f"{category.title()}: ${category_cost:.2f}")
    
    breakdown_str = "\n".join(breakdown)
    
    return (f"💰 {event_type.title()} Budget Estimate\n"
            f"📊 Guests: {guest_count} | Location: {location.title()} | Tier: {budget_tier.title()}\n\n"
            f"{breakdown_str}\n\n"
            f"💵 Total Estimated Cost: ${total_cost:.2f}\n"
            f"💡 Per Person Average: ${total_cost/guest_count:.2f}")

# Test function
def test_cost_calculators():
    """Test all cost calculator functions"""
    
    print("🧪 Testing Cost Calculator Tools:")
    
    # Test 1: Basic costs
    result1 = calculate_costs.invoke({"items": "wedding planning"})
    print(f"1. Basic costs: {result1}")
    
    # Test 2: Detailed costs
    items = {"venue": 1, "catering": 50, "decoration": 1}
    prices = {"venue": 15000, "catering": 800, "decoration": 5000}
    result2 = calculate_costs_detailed.invoke({"item_counts": items, "price_catalog": prices})
    print(f"2. Detailed costs: {result2}")
    
    # Test 3: Costs with discount
    result3 = calculate_costs_with_discount.invoke({
        "item_counts": items, 
        "price_catalog": prices,
        "discount_threshold": 30000.0,
        "discount_rate": 0.1
    })
    print(f"3. Costs with discount: {result3}")
    
    # Test 4: Event budget
    result4 = calculate_event_budget.invoke({
        "event_type": "wedding",
        "guest_count": 100,
        "location": "mumbai", 
        "budget_tier": "standard"
    })
    print(f"4. Event budget: {result4}")

if __name__ == "__main__":
    test_cost_calculators()