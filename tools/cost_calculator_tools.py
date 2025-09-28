from langchain_core.tools import tool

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
def calculate_costs_with_discount(item_counts: dict, price_catalog: dict, discount_threshold: float=100, discount_rate: float=0.1) -> str:
    """
    Calculate total cost with discount if total exceeds threshold
    """
    total_cost = 0
    for item, count in item_counts.items():
        unit_price = price_catalog.get(item, 0)
        total_cost += unit_price * count

    if total_cost > discount_threshold:
        discount = total_cost * discount_rate
        discounted_total = total_cost - discount
        return (f"Total before discount: ${total_cost:.2f}\n"
                f"Discount applied: {discount_rate*100}% (${discount:.2f})\n"
                f"Total after discount: ${discounted_total:.2f}")
    else:
        return f"No discount applied. Total cost: ${total_cost:.2f}"

