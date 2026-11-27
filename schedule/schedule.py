from flask import Flask, request
import json
from pathlib import Path
from werkzeug.exceptions import NotFound
import time

app = Flask(__name__)

PORT = 3202
HOST = '0.0.0.0'
TIMES_FILE = Path(__file__).resolve().parent / 'data' / 'times.json'

with open(TIMES_FILE, "r") as jsf:
   schedule = json.load(jsf)["schedule"]

def read():
    with open(TIMES_FILE, 'r') as jsf:
        times = json.load(jsf)["schedule"]
        return times

def readByDate(date):
    times_list = read()
    for time in times_list:
        if time["date"] == date:
            return time
    return "schedule pas trouvé", 404


def write(new_time):
    
    with open(TIMES_FILE, 'r') as jsf:
        full = json.load(jsf)


    with open(TIMES_FILE, 'w') as f:
        full["schedule"].append(new_time)

        json.dump(full, f, indent=4)
        print("ok")
 
 
@app.route("/times", methods=['GET'])
def getAllTimes():

    return read()
    
    
@app.route("/times/<timeDate>", methods=['GET'])
def getTimeByDate(timeDate):
    return readByDate(timeDate)


@app.route("/times/movie/<movieId>", methods=['GET'])
def getTimesByMovieId(movieId):
    times_list = read()
    matching_dates = []
    for time in times_list:
        if movieId in time["movies"]:
            matching_dates.append(time["date"])
    if matching_dates:
        return matching_dates
    return "schedule pas trouvé", 404


@app.route("/times", methods=['POST'])
def createTime():
    data = request.get_json()

    time_already_exists = readByDate(data.get('date'))
    if isinstance(time_already_exists, dict):
        times_list = read()
        times_list.remove(time_already_exists)
        time_already_exists["movies"].extend(data.get('movies'))
        times_list.append(time_already_exists)
        with open(TIMES_FILE, 'w') as f:
            json.dump({"schedule": times_list}, f, indent=3)
        return time_already_exists
    else:
        new_time = {
        "date": data.get('date'),
        "movies": data.get('movies')
        }
        write(new_time)
        return new_time

@app.route("/times/<timeDate>", methods=['DELETE'])
def deleteTimeByDate(timeDate):
    time = readByDate(timeDate)
    if not isinstance(time, dict):
        raise NotFound("schedule pas trouvé")
    else:
        times_list = read()
        times_list.remove(time)
        with open(TIMES_FILE, 'w') as f:
            json.dump({"schedule": times_list}, f, indent=3)
        return times_list

if __name__ == "__main__":
   print("Server running in port %s"%(PORT))
   app.run(host=HOST, port=PORT)
