from recommend import save_rating

def rate_restaurant(restaurant_name, rating):
    """
    Rate a restaurant with a score between 1 and 5
    Args:
        restaurant_name (str): Name of the restaurant
        rating (float): Rating between 1 and 5
    """
    if not isinstance(rating, (int, float)):
        raise ValueError("Rating must be a number")
    
    if not 1 <= rating <= 5:
        raise ValueError("Rating must be between 1 and 5")
    
    save_rating(restaurant_name, rating)
    return {"message": f"Thank you for rating {restaurant_name}!"}