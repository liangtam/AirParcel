from datetime import datetime
import os

def create_filekey(filename: str):
    now = datetime.now()
    curr_time_str = now.strftime("%m%d%Y%H%M%S") # to ensure no file overwrites for files with same name
    name, ext = os.path.splitext(filename)
    return name + "_" + curr_time_str+ ext