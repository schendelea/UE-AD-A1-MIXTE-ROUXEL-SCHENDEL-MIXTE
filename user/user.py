# REST API
from time import time
from pymongo import MongoClient
import os

from flask import Flask, request
import requests
import json

app = Flask(__name__)

## Configuration de la connexion à MongoDB

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
client = MongoClient(MONGO_URI)
users_col = client["db_user"]["users"]

if users_col.count_documents({}) == 0:
   with open('{}/data/users.json'.format("."), "r") as jsf:
      users = json.load(jsf)["users"]
      users_col.insert_many(users)

PORT = 3004
HOST = '0.0.0.0'


def read():
   return list(users_col.find({}, {"_id": 0}))

def readById(userId):
    user = users_col.find_one({"id": userId}, {"_id": 0})
    if user:
        return user
    return "Utilisateur non trouvé", 404


def write(new_user):
    users_col.insert_one(dict(new_user))
 
 

@app.route("/users", methods=['GET'])
def getAllUsers():

    return read()
    
    
@app.route("/users/<userId>", methods=['GET'])
def getUserById(userId):
    return readById(userId)


@app.route("/users", methods=['POST'])
def createUser():
    data = request.get_json()
    user_id = data.get('id') or data.get('name')

    # refuse si l'utilisateur.rice existe déjà
    if users_col.find_one({"id": user_id}):
        return {"error": "Cet utilisateur.rice existe déjà"}, 409

    new_user = {
      "name": data.get('name'),
      "last_active": data.get('last_active'),
      "id": user_id
    }

    write(new_user)
    return new_user


@app.route("/users/<userId>", methods=['PUT'])
def updateUser(userId):
    user = readById(userId)
    if not isinstance(user, dict):
        return "user pas trouvé"
    else:
        data = request.get_json()
        users_col.update_one({"id": userId}, {"$set": {"name": data.get('name'), "last_active": int(time())}})
        return readById(userId)


@app.route("/users/<userId>", methods=['DELETE'])
def deleteUserById(userId):
    user = readById(userId)
    if not isinstance(user, dict):
        return "user pas trouvé"
    else:
       users_col.delete_one({"id": userId})
       return read()


if __name__ == "__main__":
   print("Server running in port %s"%(PORT))
   app.run(host=HOST, port=PORT)
