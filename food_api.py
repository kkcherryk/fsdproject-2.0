import requests
import os
from dotenv import load_dotenv

load_dotenv()

# Edamam API Configuration
EDAMAM_APP_ID = os.getenv("EDAMAM_APP_ID")
EDAMAM_APP_KEY = os.getenv("EDAMAM_APP_KEY")
EDAMAM_BASE_URL = "https://api.edamam.com/api/nutrition-data"

def get_food_nutrition(food_name):
    """
    Get nutrition information for a food item using Edamam API
    """
    # Check if API keys are set
    if not EDAMAM_APP_ID or not EDAMAM_APP_KEY:
        return {
            "success": False, 
            "error": "API keys not configured. Please add EDAMAM_APP_ID and EDAMAM_APP_KEY to .env file"
        }
    
    if EDAMAM_APP_ID == "your_app_id_here" or EDAMAM_APP_KEY == "your_app_key_here":
        return {
            "success": False,
            "error": "Please replace placeholder API keys with real Edamam API credentials"
        }
    
    try:
        params = {
            "app_id": EDAMAM_APP_ID,
            "app_key": EDAMAM_APP_KEY,
            "ingr": food_name
        }
        
        print(f"Calling Edamam API for: {food_name}")
        response = requests.get(EDAMAM_BASE_URL, params=params, timeout=10)
        
        print(f"API Response Status: {response.status_code}")
        
        if response.status_code == 401:
            return {"success": False, "error": "Invalid API credentials. Check your EDAMAM_APP_ID and EDAMAM_APP_KEY"}
        
        if response.status_code == 403:
            return {"success": False, "error": "API access denied. Your API plan may have expired"}
        
        response.raise_for_status()
        data = response.json()
        
        print(f"API Response received with {len(data.get('ingredients', []))} ingredients")
        
        # Check if we have ingredients with parsed data
        if data.get("ingredients") and len(data["ingredients"]) > 0:
            ingredient = data["ingredients"][0]
            
            if ingredient.get("parsed") and len(ingredient["parsed"]) > 0:
                parsed = ingredient["parsed"][0]
                nutrients = parsed.get("nutrients", {})
                
                # Extract nutrition data from the nested structure
                calories = nutrients.get("ENERC_KCAL", {}).get("quantity", 0)
                protein = nutrients.get("PROCNT", {}).get("quantity", 0)
                carbs = nutrients.get("CHOCDF", {}).get("quantity", 0)
                fats = nutrients.get("FAT", {}).get("quantity", 0)
                weight = parsed.get("weight", 0)
                
                if calories > 0:
                    print(f"✅ Success! Found nutrition data: {calories} kcal")
                    return {
                        "food_name": food_name,
                        "calories": round(calories, 2),
                        "protein": round(protein, 2),
                        "carbs": round(carbs, 2),
                        "fats": round(fats, 2),
                        "serving_size": f"{round(weight, 0)}g",
                        "success": True
                    }
        
        # If we get here, no valid nutrition data was found
        return {
            "success": False, 
            "error": f"No nutrition data found for '{food_name}'. Try being more specific (e.g., '1 medium apple' or '100g chicken breast')"
        }
            
    except requests.exceptions.Timeout:
        return {"success": False, "error": "API request timed out. Please try again"}
    except requests.exceptions.ConnectionError:
        return {"success": False, "error": "Network error. Check your internet connection"}
    except Exception as e:
        print(f"API Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return {"success": False, "error": f"API Error: {str(e)}"}

def get_food_from_image(image_path):
    """
    Detect food from image using Clarifai AI or fallback to enhanced mock
    """
    # Try AI detection first
    try:
        from image_recognition import detect_food_with_ai
        
        print(f"🤖 Attempting AI detection for: {image_path}")
        ai_result = detect_food_with_ai(image_path)
        
        if ai_result:
            print(f"✅ AI Detection Success: {ai_result['detected_food']} ({ai_result['confidence']*100:.1f}% confidence)")
            return ai_result
        else:
            print("⚠️ AI detection returned no results, using fallback")
            
    except ImportError:
        print("⚠️ image_recognition module not found, install Clarifai: pip install clarifai-grpc")
    except Exception as e:
        print(f"⚠️ AI detection error: {str(e)}, using fallback")
    
    # Fallback to enhanced mock detection
    import random
    import os
    
    print("📋 Using enhanced mock detection")
    
    # Enhanced food database with categories
    food_database = {
        'fruits': ['apple', 'banana', 'orange', 'grapes', 'strawberry', 'mango', 'pineapple', 'watermelon'],
        'vegetables': ['carrot', 'broccoli', 'tomato', 'lettuce', 'cucumber', 'bell pepper', 'spinach'],
        'proteins': ['chicken breast', 'salmon', 'beef steak', 'eggs', 'tofu', 'pork chop'],
        'grains': ['rice', 'bread', 'pasta', 'oatmeal', 'quinoa', 'cereal'],
        'fast_food': ['pizza', 'burger', 'fries', 'hot dog', 'sandwich', 'taco', 'burrito'],
        'desserts': ['cake', 'ice cream', 'cookie', 'brownie', 'donut', 'pie'],
        'beverages': ['milk', 'juice', 'coffee', 'tea', 'smoothie'],
    }
    
    # Try to guess from filename
    filename = os.path.basename(image_path).lower()
    detected_food = None
    confidence = 0.75
    
    # Check filename for food keywords
    for category, foods in food_database.items():
        for food in foods:
            # Remove spaces and special characters for comparison
            clean_food = food.replace(' ', '').replace('-', '')
            clean_filename = filename.replace(' ', '').replace('_', '').replace('-', '')
            
            if clean_food in clean_filename:
                detected_food = food
                confidence = 0.88
                print(f"📝 Detected from filename: {detected_food}")
                break
        if detected_food:
            break
    
    # If no match in filename, use intelligent random selection
    if not detected_food:
        # Weight towards commonly photographed foods
        common_photo_foods = [
            'pizza', 'burger', 'salad', 'pasta', 'chicken breast',
            'rice bowl', 'sandwich', 'sushi', 'steak', 'salmon',
            'fries', 'eggs', 'cake', 'ice cream'
        ]
        detected_food = random.choice(common_photo_foods)
        confidence = 0.60
        print(f"🎲 Random selection: {detected_food}")
    
    return {
        "detected_food": detected_food,
        "confidence": confidence,
        "method": "mock_detection",
        "message": "⚠️ Using mock detection. Add Clarifai API key for real AI detection."
    }