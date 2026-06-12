import random
import pandas as pd
from pathlib import Path

_path_active_stations = "data/active_stations.csv"
_path_checked_stations = "data/checked_stations.csv"
_path_saved_idcjdws = "data/saved_idcjdws.csv"

def get_station_ids() -> set[str]:
  df = pd.read_csv(_path_active_stations)
  ids = [ station.station_id for station in df.itertuples(index=False) ]

  random.shuffle(ids)
  return ids

def get_saved_idcjdws() -> list[tuple[str, str]]:
  if not Path(_path_saved_idcjdws).is_file():
    return []

  df = pd.read_csv(_path_saved_idcjdws)
  data = list(df.itertuples(index=False))

  return data

def get_checked_stations() -> list[tuple[str, str]]:
  if not Path(_path_checked_stations).is_file():
    return []
  
  df = pd.read_csv(_path_checked_stations)
  data = list(df.itertuples())

  return data

def lazy_save_idcjdw(station_id: str, internal: str) -> None:
  row = pd.DataFrame({ "station_id": [station_id], "idcjdw": [internal] })

  row.to_csv(
    _path_saved_idcjdws,
    mode="a",
    header=not Path(_path_saved_idcjdws).is_file(),
    index=False
  )

def lazy_save_checked(station_id: str, exists_flag: bool) -> None:
  if not station_id: 
    return
  
  df = pd.DataFrame({
    'station_id': [station_id],
    'exists': [exists_flag]
  })

  df.to_csv(
    _path_checked_stations,
    mode="a",
    header=not Path(_path_checked_stations).is_file(),
    index=False
  )
