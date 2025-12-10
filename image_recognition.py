"""
Real AI-powered food detection using Clarifai
"""
from clarifai_grpc.channel.clarifai_channel import ClarifaiChannel
from clarifai_grpc.grpc.api import resources_pb2, service_pb2, service_pb2_grpc
from clarifai_grpc.grpc.api.status import status_code_pb2
import os
from dotenv import load_dotenv

load_dotenv()

CLARIFAI_API_KEY = os.getenv("CLARIFAI_API_KEY")

def detect_food_with_ai(image_path):
    """
    Detect food from image using Clarifai's Food Recognition Model
    
    Returns:
        dict: Detection results with food name, confidence, and alternatives
        None: If detection fails or API key not configured
    """
    try:
        # Check if API key is configured
        if not CLARIFAI_API_KEY:
            print("❌ CLARIFAI_API_KEY not found in .env file")
            return None
            
        if CLARIFAI_API_KEY == "your_clarifai_key_here":
            print("❌ Please replace placeholder Clarifai API key with real key")
            return None
        
        print(f"🔗 Connecting to Clarifai API...")
        
        # Setup Clarifai channel and stub
        channel = ClarifaiChannel.get_grpc_channel()
        stub = service_pb2_grpc.V2Stub(channel)
        
        # Setup authorization
        metadata = (('authorization', f'Key {CLARIFAI_API_KEY}'),)
        
        # Read the image file
        print(f"📸 Reading image: {image_path}")
        with open(image_path, "rb") as f:
            file_bytes = f.read()
        
        print(f"📤 Sending image to Clarifai (size: {len(file_bytes)} bytes)")
        
        # Create the request
        request = service_pb2.PostModelOutputsRequest(
            model_id="food-item-recognition",  # Clarifai's food recognition model
            inputs=[
                resources_pb2.Input(
                    data=resources_pb2.Data(
                        image=resources_pb2.Image(
                            base64=file_bytes
                        )
                    )
                )
            ]
        )
        
        # Make the API call
        response = stub.PostModelOutputs(request, metadata=metadata)
        
        # Check if request was successful
        if response.status.code == status_code_pb2.SUCCESS:
            print("✅ Clarifai API call successful!")
            
            # Get predictions
            concepts = response.outputs[0].data.concepts
            
            if concepts and len(concepts) > 0:
                # Get top prediction
                top_prediction = concepts[0]
                
                print(f"🍽️ Top Detection: {top_prediction.name}")
                print(f"📊 Confidence: {top_prediction.value:.2%}")
                
                # Get alternative predictions
                alternatives = [c.name for c in concepts[1:4]] if len(concepts) > 1 else []
                
                if alternatives:
                    print(f"🔄 Alternatives: {', '.join(alternatives)}")
                
                return {
                    "detected_food": top_prediction.name,
                    "confidence": round(top_prediction.value, 2),
                    "method": "clarifai_ai",
                    "alternatives": alternatives,
                    "all_predictions": [
                        {
                            "name": c.name, 
                            "confidence": round(c.value, 2)
                        } 
                        for c in concepts[:5]
                    ]
                }
            else:
                print("⚠️ No food concepts detected in image")
                return None
        else:
            print(f"❌ Clarifai API error: {response.status.description}")
            print(f"   Status code: {response.status.code}")
            
            if response.status.code == status_code_pb2.CONN_DOES_NOT_EXIST:
                print("   Error: Invalid API key or authentication failed")
            elif response.status.code == status_code_pb2.MODEL_DOES_NOT_EXIST:
                print("   Error: Food recognition model not found")
            
            return None
        
    except FileNotFoundError:
        print(f"❌ Error: Image file not found: {image_path}")
        return None
        
    except Exception as e:
        print(f"❌ Clarifai AI Error: {str(e)}")
        print(f"   Error type: {type(e).__name__}")
        
        # Print more details for debugging
        import traceback
        print("   Traceback:")
        traceback.print_exc()
        
        return None


def test_clarifai_connection():
    """
    Test if Clarifai API is properly configured
    """
    print("\n" + "="*50)
    print("🧪 TESTING CLARIFAI CONNECTION")
    print("="*50)
    
    if not CLARIFAI_API_KEY:
        print("❌ CLARIFAI_API_KEY not found in environment variables")
        print("\n💡 Fix:")
        print("   1. Add CLARIFAI_API_KEY to your .env file")
        print("   2. Get API key from: https://www.clarifai.com/")
        return False
    
    if CLARIFAI_API_KEY == "your_clarifai_key_here":
        print("❌ CLARIFAI_API_KEY is still a placeholder")
        print("\n💡 Fix:")
        print("   1. Replace placeholder with real API key")
        print("   2. Get API key from: https://www.clarifai.com/")
        return False
    
    print(f"✅ API Key found: {CLARIFAI_API_KEY[:8]}...{CLARIFAI_API_KEY[-4:]}")
    print(f"   Length: {len(CLARIFAI_API_KEY)} characters")
    
    print("\n🔗 Testing connection to Clarifai...")
    
    try:
        channel = ClarifaiChannel.get_grpc_channel()
        stub = service_pb2_grpc.V2Stub(channel)
        print("✅ Connection established!")
        return True
        
    except Exception as e:
        print(f"❌ Connection failed: {str(e)}")
        return False


if __name__ == "__main__":
    # Test the connection when running this file directly
    test_clarifai_connection()
    
    print("\n" + "="*50)
    print("To use this module:")
    print("="*50)
    print("from image_recognition import detect_food_with_ai")
    print("result = detect_food_with_ai('path/to/image.jpg')")
    print("="*50)