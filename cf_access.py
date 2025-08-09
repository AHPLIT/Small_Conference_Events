import requests
import datetime
from datetime import datetime as dt

# ===== Config =====
CLIENT_ID = "1651"
CLIENT_SECRET = "def1c11c7d709c3ca7210ac9f2a4e6c8"
TOKEN_URL = "https://ahplibrary.libcal.com/1.1/oauth/token"

COMM_LID = 176358 # small conference room
COMM_CAL_ID = 20722
BOOKING_DATE = datetime.date.today().isoformat()

# ===== Get the access token =====
def get_token():
    data = {
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "grant_type": "client_credentials"
    }
    try:
        response = requests.post(TOKEN_URL, data=data)
        response.raise_for_status()
        print("🔐 Access token received.")
        return response.json()["access_token"]
    except requests.RequestException as e:
        print("❌ An error occurred while connecting to LibCal API:")
        print(e)
        exit()

# ===== Get bookings for Small Conference Room and Date =====
def get_bookings(token, lid, date_str):
    url = "https://ahplibrary.libcal.com/1.1/space/bookings"
    headers = {"Authorization": f"Bearer {token}"}
    params = {
        "lid": lid,
        "date": date_str
    }

    try:
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        data = response.json()

        # Filter only approved bookings
        confirmed = [b for b in data if b.get("status", "").lower() == "confirmed"]
        print(f"✅ {len(confirmed)} confirmed booking(s) found.")
        return confirmed
    except requests.RequestException as e:
        print("❌ Failed to retrieve bookings:", e)
        return []
    
# ===== Get Events from Calendar =====
def get_events(token, cal_id, date_str):
    url = "https://ahplibrary.libcal.com/1.1/events"
    headers = {"Authorization": f"Bearer {token}"}
    params = {
        "cal_id": cal_id,
        "date": date_str,
        "days": 0,
        "limit": 100,
    }

    try:
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        events = response.json().get("events", [])
        print(f"📅 {len(events)} event(s) found.")
        
        # filter the events for small conference room
        filtered_events = []
        for e in events:
            # Handle location being a dict or string
            location_data = e.get("location", "")
            if isinstance(location_data, dict):
                location_str = location_data.get("name", "")
            else:
                location_str = location_data

            # Check if either location or title mentions the room
            if "small conference room" in location_str.lower() or \
               "small conference room" in e.get("title", "").lower():
                filtered_events.append(e)

        print(f"🏷 {len(filtered_events)} event(s) in Small Conference Room.")
        return filtered_events

    except requests.RequestException as e:
        print("❌ Failed to retrieve events:", e)
        return []
    
# ===== TIME RANGE ===== 
def format_time_range(start_str, end_str):
    start = dt.fromisoformat(start_str)
    end = dt.fromisoformat(end_str)
    return f"{start.strftime('%I:%M %p').lstrip('0')} – {end.strftime('%I:%M %p').lstrip('0')}"

# === GENERATE HTML OUTPUT ===
def generate_html(bookings, events):
    html = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1.0" />
        <!-- <meta http-equiv="refresh" content="300" /> -->
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Poppins:ital,wght@0,100;0,200;0,300;0,400;0,500;0,600;0,700;0,800;0,900;1,100;1,200;1,300;1,400;1,500;1,600;1,700;1,800;1,900&display=swap');
        </style>
        <title>Today's Bookings & Events</title>
        <style>
            body {
                font-family: Poppins, sans-serif;
                font-weight: 500;
                font-style: normal;
                background-color: #f9f9f9;
                color: #0369a1;
                padding: 20px;
                box-sizing: border-box;
                margin: auto;
            }
            h1 {
                font-size: 40px;
                text-align: center;
                color: #005a9c;
            }
            h2 {
                font-size: 30px;
                font-weight: 700;
                border-bottom: 2px solid #005a9c;
                padding-bottom: 5px;
                margin-top: 40px;
                /* color: #005a9c; */
            }
            ul {
                list-style-type: none;
                padding-left: 0;
            }
            li {
                font-size: 20px;
                font-weight: 700;
                background: #fff;
                margin-bottom: 15px;
                padding: 15px;
                border-left: 5px solid #005a9c;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            }
            .no-items {
                font-style: italic;
                color: #777;
            }
        </style>
    </head>
    <body>
        <h1>Technology Studio – Today's Schedule</h1>
    """

    # Bookings Section
    html += "<h2><span style='color:#4d7c0f;'>Confirmed Bookings</span></h2>\n"
    if bookings:
        html += "<ul>\n"
        for b in bookings:
            time_range = format_time_range(b['from'], b['to'])
            html += f"<li>{b['title']} : {time_range}</li>\n"
        html += "</ul>\n"
    else:
        html += "<p class='no-items'>No confirmed bookings today.</p>\n"

    # Events Section
    html += "<h2><span style='color:#d97706;'>Events</span></h2>\n"
    if events:
        html += "<ul>\n"
        for e in events:
            time_range = format_time_range(e['start'], e['end'])
            html += f"<li>{e['title']} : {time_range}</li>\n"
        html += "</ul>\n"
    else:
        html += "<p class='no-items'>No events today.</p>\n"

    html += """
    </body>
    </html>
    """
    return html

# === MAIN SCRIPT ===
if __name__ == "__main__":
    token = get_token()
    bookings = get_bookings(token, COMM_LID, BOOKING_DATE)
    events = get_events(token, COMM_CAL_ID, BOOKING_DATE)
    html = generate_html(bookings, events)

    # Output HTML to file
    with open("index.html", "w", encoding="utf-8") as f:
        f.write(html)
    print("✅ HTML written to index.html")
