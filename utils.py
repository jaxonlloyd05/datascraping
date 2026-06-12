# hardcoded scripts i used when originally experimenting with this idea, will be adapted at some point

import pandas as pd
from pathlib import Path

# i forgot what this was about
def _fix_dirs(path, mnths):
  curr = Path(path)
  files = [p for p in curr.iterdir() if p.is_file()]

  for m in mnths:
    dest = Path(f"{path}/{m}")
    dest.mkdir(parents=True, exist_ok=True)

    selected = [ x for x in files if f"{m}" in x.name ]
    for i in selected:
      moveto = dest / i.name
      i.rename(moveto)

# original text file table of stations and their data into a csv file
def _format_csv_from_txt(src ,dest):
  colspecs = [
    (0, 7),    # station_id
    (7, 13),   # dist
    (13, 54),  # name
    (54, 62),  # start
    (62, 70),  # end
    (70, 79),  # lat
    (79, 89),  # lon 
    (89, 104),  # source
    (104, 108),  # sta
    (108, 119),  # height (m)
    (119, 128),  # bar_ht
    (128, 135)   # wmo
  ]
  
  df = pd.read_fwf(
    src,
    colspecs=colspecs,
    header=None,
    names=[
      "station_id",
      "dist",
      "name",
      "start",
      "end",
      "lat",
      "lon",
      "source",
      "sta",
      "height (m)",
      "bar_ht",
      "wmo"
    ]
  )
  df.to_csv(dest, index=False)

# cant combine into format_csv so it can be ran after manual adjustments
def _format_stations(src, dest):
  df = pd.read_csv(src)
  df = df[df["end"].isna()]
  df.to_csv(dest, index=False)

# my dumbass forgot to remember checks for later reruns (batch lims), so had to migrate data across
def _chk_from_svd():
  df1 = pd.read_csv('data/saved_idcjdws.csv')
  d1 = list(df1.itertuples(index=False))

  df2 = pd.DataFrame({
    "station_id": [x.station_id for x in d1],
    "exists": [True for _ in d1]
  })

  df2.to_csv('data/checked_stations.csv', index=False)