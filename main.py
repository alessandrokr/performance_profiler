import argparse
import time
import csv
import subprocess

parser = argparse.ArgumentParser()

parser.add_argument("-f", "--file", help="output csv file")
parser.add_argument("-ch", "--cpuheat", help="profile cpu heat", action="store_true")
parser.add_argument("-i", "--interval", help="profile interval (seconds)", type=int, default=5)

args = parser.parse_args()

# Default filename with timestamp if no file is given
csv_filename = time.strftime("%Y-%m-%d-%H-%M-%S")
if args.file:
    csv_filename = args.file

def get_rpi_temp():
    """Read Raspberry Pi CPU temperature via vcgencmd"""
    result = subprocess.run(
        ["vcgencmd", "measure_temp"],
        capture_output=True,
        text=True
    )
    if result.returncode == 0:
        output = result.stdout.strip()
        # Output looks like: temp=54.3'C -> extract number
        try:
            return float(output.split("=")[1].replace("'C", ""))
        except (IndexError, ValueError):
            return None
    return None

with open(csv_filename + ".csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["timestamp", "cpu_temp_celsius"])  # CSV header

    print(f"[INFO] Logging CPU heat every {args.interval} seconds into {csv_filename}.csv")
    try:
        while True:
            if args.cpuheat:
                current_temp = get_rpi_temp()
                if current_temp is not None:
                    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
                    writer.writerow([timestamp, current_temp])
                    f.flush()
                    print(f"[{timestamp}] CPU Temp: {current_temp:.1f} °C")
                else:
                    print("[ERROR] Failed to read CPU temperature.")
            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("\n[INFO] Stopped logging.")