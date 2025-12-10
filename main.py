from fastapi import FastAPI, UploadFile, File, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import List
import shutil
import os
from pathlib import Path

from database import get_db, FoodLog
from food_api import get_food_nutrition, get_food_from_image

app = FastAPI(title="Food Calorie Detection API")

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create uploads directory
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

@app.get("/")
def read_root():
    return {
        "message": "Food Calorie Detection API",
        "version": "1.0",
        "endpoints": ["/detect-food", "/search-food", "/logs", "/stats"]
    }

@app.post("/detect-food")
async def detect_food(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """
    Upload an image and detect food with calorie information
    """
    try:
        # Save uploaded file
        file_path = UPLOAD_DIR / file.filename
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Detect food from image (mock for now)
        detection_result = get_food_from_image(str(file_path))
        detected_food = detection_result["detected_food"]
        
        # Get nutrition information
        nutrition_data = get_food_nutrition(f"1 serving of {detected_food}")
        
        if nutrition_data.get("success"):
            # Save to database
            food_log = FoodLog(
                food_name=detected_food,
                calories=nutrition_data["calories"],
                protein=nutrition_data["protein"],
                carbs=nutrition_data["carbs"],
                fats=nutrition_data["fats"],
                serving_size=str(nutrition_data["serving_size"]),
                image_path=str(file_path)
            )
            db.add(food_log)
            db.commit()
            db.refresh(food_log)
            
            return {
                "success": True,
                "detection": detection_result,
                "nutrition": nutrition_data,
                "log_id": food_log.id
            }
        else:
            return {
                "success": False,
                "error": "Could not fetch nutrition data",
                "detected_food": detected_food
            }
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/search-food")
async def search_food(food_query: dict, db: Session = Depends(get_db)):
    """
    Search for food by name and get nutrition info
    """
    try:
        food_name = food_query.get("food_name", "")
        
        if not food_name:
            raise HTTPException(status_code=400, detail="food_name is required")
        
        nutrition_data = get_food_nutrition(food_name)
        
        if nutrition_data.get("success"):
            # Save to database
            food_log = FoodLog(
                food_name=nutrition_data["food_name"],
                calories=nutrition_data["calories"],
                protein=nutrition_data["protein"],
                carbs=nutrition_data["carbs"],
                fats=nutrition_data["fats"],
                serving_size=str(nutrition_data["serving_size"])
            )
            db.add(food_log)
            db.commit()
            db.refresh(food_log)
            
            return {
                "success": True,
                "nutrition": nutrition_data,
                "log_id": food_log.id
            }
        else:
            return nutrition_data
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/logs")
def get_logs(limit: int = 10, db: Session = Depends(get_db)):
    """
    Get recent food logs
    """
    logs = db.query(FoodLog).order_by(FoodLog.timestamp.desc()).limit(limit).all()
    return {"logs": logs}

@app.get("/stats/today")
def get_today_stats(db: Session = Depends(get_db)):
    """
    Get today's calorie and macro statistics
    """
    from datetime import timezone
    today = datetime.now(timezone.utc).date()
    logs = db.query(FoodLog).filter(
        FoodLog.timestamp >= datetime.combine(today, datetime.min.time())
    ).all()
    
    total_calories = sum(log.calories for log in logs)
    total_protein = sum(log.protein for log in logs)
    total_carbs = sum(log.carbs for log in logs)
    total_fats = sum(log.fats for log in logs)
    week_ago = today - timedelta(days=7)
    return {
        "date": str(today),
        "total_calories": round(total_calories, 2),
        "total_protein": round(total_protein, 2),
        "total_carbs": round(total_carbs, 2),
        "total_fats": round(total_fats, 2),
        "meal_count": len(logs),
        "meals": logs
    }

@app.get("/stats/week")
def get_week_stats(db: Session = Depends(get_db)):
    """
    Get weekly statistics for chart display
    """
    today = datetime.utcnow().date()
    week_ago = today - timedelta(days=7)
    
    logs = db.query(FoodLog).filter(
        FoodLog.timestamp >= datetime.combine(week_ago, datetime.min.time())
    ).all()
    
    # Group by date
    daily_stats = {}
    for log in logs:
        date_key = log.timestamp.date()
        if date_key not in daily_stats:
            daily_stats[date_key] = {"calories": 0, "meals": 0}
        daily_stats[date_key]["calories"] += log.calories
        daily_stats[date_key]["meals"] += 1
    
    # Format for frontend chart
    chart_data = [
        {
            "date": str(date),
            "calories": round(stats["calories"], 2),
            "meals": stats["meals"]
        }
        for date, stats in sorted(daily_stats.items())
    ]
    
    return {"week_data": chart_data}

@app.delete("/logs/{log_id}")
def delete_log(log_id: int, db: Session = Depends(get_db)):
    """
    Delete a food log entry
    """
    log = db.query(FoodLog).filter(FoodLog.id == log_id).first()
    if not log:
        raise HTTPException(status_code=404, detail="Log not found")
    
    db.delete(log)
    db.commit()
    return {"success": True, "message": "Log deleted"}

@app.get("/health-tips")
def get_health_tips():
    """
    Get daily health tips and nutrition advice
    """
    tips = [
        {
            "title": "Stay Hydrated",
            "description": "Drink at least 8 glasses of water daily for optimal health.",
            "icon": "💧"
        },
        {
            "title": "Protein Power",
            "description": "Include protein in every meal to maintain muscle mass and feel fuller.",
            "icon": "🥩"
        },
        {
            "title": "Colorful Plate",
            "description": "Eat a variety of colorful vegetables for diverse nutrients.",
            "icon": "🥗"
        },
        {
            "title": "Portion Control",
            "description": "Use smaller plates to naturally reduce portion sizes.",
            "icon": "🍽️"
        },
        {
            "title": "Move More",
            "description": "Aim for 30 minutes of activity daily to burn extra calories.",
            "icon": "🏃"
        }
    ]
    
    return {"tips": tips}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)