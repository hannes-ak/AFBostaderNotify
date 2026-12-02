import os

import requests
import truststore
import json
from datetime import date, datetime
from python_ntfy import NtfyClient

truststore.inject_into_ssl()

URL = "https://afbostader.se/DiremoApi/redimo/rest/vacantproducts?lang=sv_SE&type=1"
already_seen_units ="units.json"

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "sv-SE,sv;q=0.9,en-US;q=0.8,en;q=0.7",
    "Referer": "https://www.afbostader.se/",
}

#Lägg till egen Ntfy topic key inne i parametern för stöd för mobil notifikationer
client = NtfyClient(topic="")

def get_unit_list(url : str): # Hämtar hem listan med alla bostäder och konverterar den till en dictionary
    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        return response.json()
    else:
        client.send("Kunde inte nå servern", actions=[client.ViewAction(label="Oppna AFBostader", url="https://www.afbostader.se/lediga-bostader/"),])
        return

def sort_new_units(units: dict) -> dict: #Tar bort alla korridorsrum och novisch bostäder
    appartments = {}
    for unit in units["product"]:
        if (
                unit["type"] == "Lägenhet"      and
                unit["priority"] != "Novisch"   and
                float(unit["sqrMtrs"]) > 30     and
                int(unit["rent"]) < 6000
        ):
            appartments[unit["productId"]] = unit
    return appartments

def check_units(): #Hämtar de nya bostäder som lagts ut idag och skickar en notis med antalet nya bostäder som uppfyller villkoret
    if (not os.path.exists(already_seen_units)):
        with open(already_seen_units, 'w') as fp:
            json.dump({}, fp)
    units = get_unit_list(URL)
    if units is None:
        return
    apps = sort_new_units(units)
    clean_up_units()
    new_units = save_and_compare_new_units(apps)
    client.send(f"Det finns {len(new_units)} nya bostäder ute", actions=[client.ViewAction(label="Oppna AFBostader", url="https://www.afbostader.se/lediga-bostader/"),])

def clean_up_units(): # Rensar bort bostäder vars sista bokningsdatum passerat
    with open(already_seen_units, 'r') as file:
        data = json.load(file)

    today = date.today()
    cleaned_units_dict = {}

    for unit in data.values():
        reserve_until = datetime.strptime(unit["reserveUntilDate"], '%Y-%m-%d').date()
        if today < reserve_until:
            cleaned_units_dict[unit["productId"]] = unit

    with open(already_seen_units, 'w') as file:
        json.dump(cleaned_units_dict, file)

def save_and_compare_new_units(units: dict): #Jämför "nya" bostäder med de som redan finns sparade
    with open(already_seen_units, 'r') as file:
        data = json.load(file)

        new_units = {}
        for unit in units:
            if unit not in data:
                new_units[unit] = units[unit]

        data.update(units)

    with open(already_seen_units, 'w') as file:
        json.dump(data, file)
    return new_units

if __name__ == "__main__":
    check_units()
