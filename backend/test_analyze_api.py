import requests

def test_api():
    try:
        with open("test_calendar.csv", "rb") as f:
            files = {'file': ('calendar.csv', f, 'text/csv')}
            response = requests.post("http://localhost:8000/api/analyze", files=files)
            print("Status:", response.status_code)
            if response.status_code != 200:
                print("Error Response:", response.text)
            else:
                print("Success")
    except Exception as e:
        print("Request failed:", e)

if __name__ == "__main__":
    test_api()
