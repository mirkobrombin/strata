"""Writes page/horizons.csv: Apophis seen from the centre of the Earth every 5 minutes from 12 to 15 April 2029 in
JPL Horizons. Seconds since 1 January 2021 (TDB), km and km/s, ICRF axes."""
import os, urllib.parse, urllib.request

fields = {"format": "text", "COMMAND": "'DES=2099942;'", "OBJ_DATA": "'NO'", "MAKE_EPHEM": "'YES'", "EPHEM_TYPE": "'VECTORS'",
          "CENTER": "'500@399'", "REF_PLANE": "'FRAME'", "OUT_UNITS": "'KM-S'", "VEC_TABLE": "'2'", "CSV_FORMAT": "'YES'",
          "START_TIME": "'2029-Apr-12 00:00'", "STOP_TIME": "'2029-Apr-15 00:00'", "STEP_SIZE": "'5m'"}
address = "https://ssd.jpl.nasa.gov/api/horizons.api?" + urllib.parse.urlencode(fields)
with urllib.request.urlopen(address, timeout=60) as answer:
    text = answer.read().decode()
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../page/horizons.csv"), "w") as file:
    file.write("time_s,x_km,y_km,z_km,vx_km_s,vy_km_s,vz_km_s\n")
    for row in text.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines():
        parts = [x.strip() for x in row.split(",")]
        file.write(",".join([str(round((float(parts[0]) - 2459215.5) * 1440) * 60)] + parts[2:8]) + "\n")
