from __future__ import annotations

import random
from datetime import date, timedelta


KARNATAKA_DISTRICTS = [
    ("Bagalkote", 16.1725, 75.6557, ["Bagalkote", "Badami", "Bilagi", "Hunagund", "Jamkhandi", "Mudhol"]),
    ("Ballari", 15.1394, 76.9214, ["Ballari", "Kampli", "Kurugodu", "Sanduru", "Siruguppa"]),
    ("Belagavi", 15.8497, 74.4977, ["Athani", "Bailhongal", "Belagavi", "Chikodi", "Gokak", "Hukkeri", "Kagwad", "Khanapur", "Ramdurg", "Savadatti"]),
    ("Bengaluru Rural", 13.2847, 77.6070, ["Devanahalli", "Doddaballapura", "Hoskote", "Nelamangala"]),
    ("Bengaluru Urban", 12.9716, 77.5946, ["Anekal", "Bengaluru East", "Bengaluru North", "Bengaluru South", "Yelahanka"]),
    ("Bidar", 17.9104, 77.5199, ["Aurad", "Basavakalyan", "Bhalki", "Bidar", "Chitgoppa", "Humnabad"]),
    ("Chamarajanagara", 11.9261, 76.9437, ["Chamarajanagara", "Gundlupet", "Hanur", "Kollegal", "Yelandur"]),
    ("Chikkaballapura", 13.4355, 77.7315, ["Bagepalli", "Chikkaballapura", "Chintamani", "Gauribidanur", "Gudibanda", "Sidlaghatta"]),
    ("Chikkamagaluru", 13.3161, 75.7720, ["Ajjampura", "Chikkamagaluru", "Kadur", "Koppa", "Mudigere", "Narasimharajapura", "Sringeri", "Tarikere"]),
    ("Chitradurga", 14.2251, 76.3980, ["Challakere", "Chitradurga", "Hiriyur", "Holalkere", "Hosadurga", "Molakalmuru"]),
    ("Dakshina Kannada", 12.9141, 74.8560, ["Bantwal", "Belthangady", "Mangaluru", "Moodabidri", "Puttur", "Sullia"]),
    ("Davanagere", 14.4644, 75.9218, ["Channagiri", "Davanagere", "Harihara", "Honnali", "Jagalur", "Nyamathi"]),
    ("Dharwad", 15.4589, 75.0078, ["Alnavar", "Dharwad", "Hubballi", "Kalghatgi", "Kundgol", "Navalgund"]),
    ("Gadag", 15.4319, 75.6355, ["Gadag", "Gajendragad", "Lakshmeshwar", "Mundargi", "Nargund", "Ron", "Shirahatti"]),
    ("Hassan", 13.0033, 76.1004, ["Alur", "Arkalgud", "Arsikere", "Belur", "Channarayapatna", "Hassan", "Holenarasipura", "Sakleshpur"]),
    ("Haveri", 14.7951, 75.3991, ["Byadagi", "Hangal", "Haveri", "Hirekerur", "Ranebennur", "Rattihalli", "Savanur", "Shiggaon"]),
    ("Kalaburagi", 17.3297, 76.8343, ["Afzalpur", "Aland", "Chincholi", "Chitapur", "Jevargi", "Kalaburagi", "Sedam", "Shahabad"]),
    ("Kodagu", 12.4244, 75.7382, ["Kushalanagara", "Madikeri", "Ponnampet", "Somwarpet", "Virajpet"]),
    ("Kolar", 13.1367, 78.1296, ["Bangarapet", "Kolar", "Malur", "Mulbagal", "Srinivaspur"]),
    ("Koppal", 15.3505, 76.1567, ["Gangavathi", "Kanakagiri", "Karatagi", "Koppal", "Kushtagi", "Yelburga"]),
    ("Mandya", 12.5222, 76.8958, ["Krishnarajpet", "Maddur", "Malavalli", "Mandya", "Nagamangala", "Pandavapura", "Srirangapatna"]),
    ("Mysuru", 12.2958, 76.6394, ["Heggadadevankote", "Hunsur", "Krishnarajanagara", "Mysuru", "Nanjangud", "Piriyapatna", "Saragur", "Tirumakudalu Narasipura"]),
    ("Raichur", 16.2076, 77.3463, ["Devadurga", "Lingsugur", "Manvi", "Maski", "Raichur", "Sindhanur", "Sirwar"]),
    ("Ramanagara", 12.7209, 77.2799, ["Channapatna", "Kanakapura", "Magadi", "Ramanagara"]),
    ("Shivamogga", 13.9299, 75.5681, ["Bhadravathi", "Hosanagara", "Sagara", "Shikaripura", "Shivamogga", "Sorab", "Thirthahalli"]),
    ("Tumakuru", 13.3379, 77.1173, ["Chikkanayakanahalli", "Gubbi", "Koratagere", "Kunigal", "Madhugiri", "Pavagada", "Sira", "Tiptur", "Tumakuru", "Turuvekere"]),
    ("Udupi", 13.3409, 74.7421, ["Brahmavara", "Byndoor", "Hebri", "Kapu", "Karkala", "Kundapura", "Udupi"]),
    ("Uttara Kannada", 14.8185, 74.1416, ["Ankola", "Bhatkal", "Dandeli", "Haliyal", "Honnavar", "Karwar", "Kumta", "Mundgod", "Siddapur", "Sirsi", "Yellapura"]),
    ("Vijayanagara", 15.3350, 76.4600, ["Hadagali", "Hagaribommanahalli", "Harapanahalli", "Hospete", "Kudligi"]),
    ("Vijayapura", 16.8302, 75.7100, ["Basavana Bagewadi", "Indi", "Muddebihal", "Sindagi", "Talikote", "Vijayapura"]),
    ("Yadgir", 16.7623, 77.1447, ["Gurmitkal", "Hunsgi", "Shahapur", "Shorapur", "Vadagera", "Yadgir"]),
]

CRIME_PATTERNS = [
    ("THEFT", "MOBILE OR BAG THEFT"),
    ("ROBBERY", "CHAIN SNATCHING OR STREET ROBBERY"),
    ("ASSAULT", "ASSAULT NEAR PUBLIC AREA"),
    ("BATTERY", "LOCAL DISPUTE OR STREET FIGHT"),
    ("BURGLARY", "HOUSE OR SHOP BREAK-IN"),
    ("MOTOR VEHICLE THEFT", "TWO-WHEELER OR CAR THEFT"),
    ("CRIMINAL DAMAGE", "PROPERTY OR VEHICLE DAMAGE"),
]

RISK_WEIGHTS = {
    "HOMICIDE": 5,
    "ROBBERY": 4,
    "ASSAULT": 4,
    "BATTERY": 3,
    "BURGLARY": 3,
    "MOTOR VEHICLE THEFT": 3,
    "NARCOTICS": 2,
    "CRIMINAL DAMAGE": 2,
    "THEFT": 2,
    "CRIMINAL TRESPASS": 1,
}


def generate_karnataka_records() -> list[dict]:
    rng = random.Random(42)
    records = []
    start = date(2026, 1, 1)

    for district_index, (district, lat, lng, taluks) in enumerate(KARNATAKA_DISTRICTS):
        for taluk_index, taluk in enumerate(taluks):
            incident_count = 9 + ((district_index + taluk_index) % 7)
            for incident_index in range(incident_count):
                crime_type, description = CRIME_PATTERNS[(district_index + taluk_index + incident_index) % len(CRIME_PATTERNS)]
                records.append(
                    {
                        "date": str(start + timedelta(days=(district_index * 7 + taluk_index + incident_index) % 150)),
                        "primary_type": crime_type,
                        "description": f"{description} - {taluk}",
                        "district": district,
                        "taluk": taluk,
                        "weight": RISK_WEIGHTS.get(crime_type, 1),
                        "latitude": round(lat + rng.uniform(-0.16, 0.16), 6),
                        "longitude": round(lng + rng.uniform(-0.16, 0.16), 6),
                    }
                )

    return records
