import json, os
os.makedirs("out", exist_ok=True)
json.dump({'north': 3946.17, 'east': 3374.77, 'south': 5579.05, 'west': 3707.37}, open("out/summary.json", "w"))
