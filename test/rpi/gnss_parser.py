import serial

def parse_lat_lon(lat, lat_dir, lon, lon_dir):
    """Convert NMEA lat/lon to decimal degrees"""
    if not lat or not lon:
        return None, None

    # Latitude: ddmm.mmmm
    lat_deg = float(lat[:2])
    lat_min = float(lat[2:])
    latitude = lat_deg + (lat_min / 60.0)

    # Longitude: dddmm.mmmm
    lon_deg = float(lon[:3])
    lon_min = float(lon[3:])
    longitude = lon_deg + (lon_min / 60.0)

    # दिशा (N/S/E/W)
    if lat_dir == 'S':
        latitude = -latitude
    if lon_dir == 'W':
        longitude = -longitude

    return latitude, longitude


def parse_gga(sentence):
    parts = sentence.split(',')

    if len(parts) < 15:
        return None

    lat, lat_dir = parts[2], parts[3]
    lon, lon_dir = parts[4], parts[5]
    fix_quality = parts[6]
    num_satellites = parts[7]
    altitude = parts[9]

    latitude, longitude = parse_lat_lon(lat, lat_dir, lon, lon_dir)

    return {
        "type": "GGA",
        "latitude": latitude,
        "longitude": longitude,
        "fix_quality": int(fix_quality) if fix_quality else 0,
        "satellites": int(num_satellites) if num_satellites else 0,
        "altitude": float(altitude) if altitude else 0.0
    }


def parse_rmc(sentence):
    parts = sentence.split(',')

    if len(parts) < 12:
        return None

    status = parts[2]
    lat, lat_dir = parts[3], parts[4]
    lon, lon_dir = parts[5], parts[6]
    speed = parts[7]
    course = parts[8]

    latitude, longitude = parse_lat_lon(lat, lat_dir, lon, lon_dir)

    return {
        "type": "RMC",
        "status": status,
        "latitude": latitude,
        "longitude": longitude,
        "speed_knots": float(speed) if speed else 0.0,
        "course": float(course) if course else 0.0
    }


def main():
    ser = serial.Serial('/dev/ttyUSB0', 9600, timeout=1)

    print("Reading GNSS data...")

    while True:
        try:
            line = ser.readline().decode('ascii', errors='ignore').strip()

            if not line.startswith('$'):
                continue

            if line.startswith('$GPGGA') or line.startswith('$GNGGA'):
                data = parse_gga(line)
                if data:
                    print("[GGA]", data)

            elif line.startswith('$GPRMC') or line.startswith('$GNRMC'):
                data = parse_rmc(line)
                if data:
                    print("[RMC]", data)

        except KeyboardInterrupt:
            print("\nExiting...")
            break
        except Exception as e:
            print("Error:", e)


if __name__ == "__main__":
    main()

