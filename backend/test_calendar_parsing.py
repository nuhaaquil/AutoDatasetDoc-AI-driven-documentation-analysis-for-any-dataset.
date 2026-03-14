import pandas as pd
from services.analyzer import extract_schema

def test_cal():
    try:
        df = pd.read_csv("test_calendar.csv")
        print("Read CSV successfully. Shape:", df.shape)
        
        with open("test_calendar.csv", "rb") as f:
            content = f.read()
            
        print("Now calling analyze_dataset...")
        from services.analyzer import analyze_dataset
        res = analyze_dataset(content, "calendar.csv")
        print("Analyzed successfully! Keys:", res.keys())
    except Exception as e:
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_cal()
