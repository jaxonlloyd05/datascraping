import random
import time
import os
import sys
from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from pathlib import Path
import handle_csv as hcsv


def _chrome_download_options(path: str):
    abs_path = str(Path(path).resolve())
    Path(abs_path).mkdir(parents=True, exist_ok=True)

    prefs = {
        "download.default_directory": abs_path,
        "download.prompt_for_download": False,
        "download.directory_upgrade": True,
        "safebrowsing.enabled": True,
    }

    options = webdriver.ChromeOptions()
    options.add_experimental_option("prefs", prefs)
    options.add_argument("--no-sandbox")

    return options, abs_path

def _url_station_data(station_id) -> str:
  load_dotenv()
  data = os.getenv('URL_STATION_DATA')

  if not data:
    print('[ERROR] environment variables missing station url!')
    sys.exit(1)
    
  return data.replace('<station_id>', station_id)

def _url_climate_data(idcjdw: str, yyyymm: str) -> str:
  load_dotenv()
  data = os.getenv('URL_CLIMATE_DATA')

  if not data:
    print('[ERROR] environment variables missing climate url!')
    sys.exit(1)

  return data.replace('<yyyymm>', yyyymm).replace('<idcjdw>', idcjdw)

def get_idcjdw_ids(
  use_saved: bool = True,
  timeout: tuple[int, int] = (10, 60),
  force_ids: list[str] | None = None
) -> list[str]:
  print(" ----- COLLECTING INTERNAL STATION IDS ----- ")

  collected = []
  scanned = []

  if use_saved:
    att = hcsv.get_saved_idcjdws()
    ctt = hcsv.get_checked_stations()

    scanned += [x.station_id for x in ctt]
    collected +=   [x.idcjdw for x in att]

  station_ids = force_ids if force_ids else hcsv.get_station_ids()

  print(f'[LOG] | {((len(scanned)/len(station_ids))*100):.1f}% | total: {len(station_ids)}, scanned: {len(scanned)}, collected: {len(collected)}') 
  
  for index, id in enumerate(station_ids):
    if id in scanned:
      print(f"{index+1}. [SKIPPING] already collected data for {id}")
      continue

    driver = webdriver.Chrome()
    driver.get(_url_station_data(id))

    try: 
      node = WebDriverWait(driver, 2).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "p.info"))
      )

      idcjdw_id = node.text.split(".", 1)[0]

      collected.append(idcjdw_id)
      hcsv.lazy_save_idcjdw(id, idcjdw_id)
      hcsv.lazy_save_checked(id, True)

      print(f"{index+1}. [SUCCESS] found weather data for station {id}: {idcjdw_id}!")
    except:
      hcsv.lazy_save_checked(id, False)
      print(f"{index+1}. [FAILED] no weather data for station {id}")

    driver.close()

    if not len(station_ids) == index+1:
      rand = random.randint(timeout[0], timeout[1])

      print(f"[REST] {rand}s")
      time.sleep(rand)

  # csv_man.save_idcjdws(station_ids, collected)
  return collected

def get_weather_data(
    years: tuple[int, int] = (2025, 2027),
    timeout: tuple[int, int] = (1, 10)
) -> None:
    att = hcsv.get_saved_idcjdws()

    for index, station in enumerate(att):
        for year in range(years[0], years[1]):
            for month in range(1, 13):
                folder = f'data/{year}{month:02}'
                filename = f'{station.idcjdw}.{year}{month:02}.csv'
                file = f'{folder}/{filename}'

                if Path(file).is_file():
                    print(f'[SKIPPING] {file} already exists')
                    continue
                
                if year == 2026 and month > 5:
                   continue

                options, abs_folder = _chrome_download_options(folder)
                driver = webdriver.Chrome(options)

                # CDP command forces Chrome to actually respect the download path
                driver.execute_cdp_cmd(
                    "Page.setDownloadBehavior",
                    {"behavior": "allow", "downloadPath": abs_folder}
                )

                driver.get(_url_climate_data(station.idcjdw, f'{year}{month:02}'))
                time.sleep(5)
                driver.quit()

                print(f'[SUCCESS] {file} created!')

                if not len(att) == index+1:
                    rand = random.randint(timeout[0], timeout[1])
                    print(f"[REST] {rand}s")
                    time.sleep(rand)


if __name__ == '__main__':
  # get_idcjdw_ids(timeout=[10, 60])
  get_weather_data()
