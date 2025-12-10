import requests
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

print("=" * 50)
print("🔍 TESTING EDAMAM API")
print("=" * 50)

# Get API keys from .env
app_id = os.getenv("EDAMAM_APP_ID")
app_key = os.getenv("EDAMAM_APP_KEY")

# Check if keys exist
if not app_id or not app_key:
    print("\n❌ ERROR: API keys not found in .env file!")
    print("\nPlease add these to your .env file:")
    print("EDAMAM_APP_ID=your_app_id")
    print("EDAMAM_APP_KEY=your_app_key")
    exit()

# Check if keys are placeholders
if app_id == "your_app_id_here" or app_key == "your_app_key_here":
    print("\n❌ ERROR: API keys are still placeholders!")
    print("\nYou need to replace them with real API keys from:")
    print("https://developer.edamam.com/")
    exit()

# Show partial keys (for security)
print(f"\n✓ APP_ID found: {app_id[:5]}...{app_id[-3:]} (length: {len(app_id)})")
print(f"✓ APP_KEY found: {app_key[:5]}...{app_key[-3:]} (length: {len(app_key)})")

# Test the API
print("\n" + "=" * 50)
print("📡 CALLING EDAMAM API")
print("=" * 50)

food_query = "1 medium apple"
url = "https://api.edamam.com/api/nutrition-data"

params = {
    "app_id": app_id,
    "app_key": app_key,
    "ingr": food_query
}

print(f"\nFood Query: {food_query}")
print(f"API URL: {url}")
print("\nSending request...")

try:
    response = requests.get(url, params=params, timeout=10)
    
    print(f"\n📊 Response Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        
        if data.get("calories", 0) > 0:
            print("\n✅ SUCCESS! API is working!")
            print("\n🍎 Nutrition Data:")
            print(f"   Calories: {data.get('calories', 0)} kcal")
            print(f"   Protein: {data.get('totalNutrients', {}).get('PROCNT', {}).get('quantity', 0):.2f}g")
            print(f"   Carbs: {data.get('totalNutrients', {}).get('CHOCDF', {}).get('quantity', 0):.2f}g")
            print(f"   Fats: {data.get('totalNutrients', {}).get('FAT', {}).get('quantity', 0):.2f}g")
            print(f"   Weight: {data.get('totalWeight', 0)}g")
            print("\n🎉 Your API keys are working correctly!")
        else:
            print("\n⚠️ WARNING: API returned 0 calories")
            print("Response data:", data)
            print("\nTry a more specific query like:")
            print("- 1 medium apple")
            print("- 100g chicken breast")
            print("- 2 eggs")
    
    elif response.status_code == 401:
        print("\n❌ ERROR 401: Unauthorized")
        print("Your API keys are invalid or incorrect.")
        print("\n🔧 How to fix:")
        print("1. Go to https://developer.edamam.com/")
        print("2. Log in to your account")
        print("3. Go to 'Applications' or 'Dashboard'")
        print("4. Copy your APP_ID and APP_KEY")
        print("5. Update your .env file")
    
    elif response.status_code == 403:
        print("\n❌ ERROR 403: Forbidden")
        print("Your API access may have expired or reached the limit.")
        print("\n🔧 How to fix:")
        print("1. Check your Edamam account")
        print("2. Verify your plan is active")
        print("3. Check if you exceeded the free tier limit (10,000/month)")
    
    else:
        print(f"\n❌ ERROR: Unexpected status code {response.status_code}")
        print("Response:", response.text)

except requests.exceptions.Timeout:
    print("\n❌ ERROR: Request timed out")
    print("Check your internet connection")

except requests.exceptions.ConnectionError:
    print("\n❌ ERROR: Connection failed")
    print("Check your internet connection")

except Exception as e:
    print(f"\n❌ ERROR: {str(e)}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 50)
print("TEST COMPLETE")
print("=" * 50)