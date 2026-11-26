# REST API
from time import time
from xmlrpc import client
from pymongo import MongoClient
import os

from flask import Flask, request
import requests
import json

app = Flask(__name__)

## Configuration de la connexion à MongoDB

os.getenv("MONGO_URI", "mongodb://localhost:27017/")
users_col = client["db_user"]["users"]

if users_col.count_documents({}) == 0:
   with open('{}/data/users.json'.format("."), "r") as jsf:
      users = json.load(jsf)["users"]
      users_col.insert_many(users)

PORT = 3004
HOST = '0.0.0.0'


def read():
    with open('{}/data/users.json'.format("."), 'r') as jsf:
        users = json.load(jsf)["users"]
        return users

def readById(userId):
    users_list = read()
    for user in users_list:
        if user["id"] == userId:
            return user
    return "Utilisateur non trouvé", 404


def write(new_user):
    
    with open('{}/data/users.json'.format("."), 'r') as jsf:
        full = json.load(jsf)


    with open('{}/data/users.json'.format("."), 'w') as f:
        full["users"].append(new_user)

        json.dump(full, f, indent=4)
        print("ok")
 
 

@app.route("/users", methods=['GET'])
def getAllUsers():

    return read()
    
    
@app.route("/users/<userId>", methods=['GET'])
def getUserById(userId):
    return readById(userId)


@app.route("/users", methods=['POST'])
def createUser():
    data = request.get_json()

    new_user = {
      "name": data.get('name'),
      "last_active": data.get('last_active'),
      "id": data.get('name')
    }

    write(new_user)
    return new_user


@app.route("/users/<userId>", methods=['PUT'])
def updateUser(userId):
    user = readById(userId)
    if not isinstance(user, dict):
        return "user pas trouvé"
    else:
        users_list = read()
        users_list.remove(user)
        data = request.get_json()
        user["name"] = data.get('name')
        user["last_active"] = int(time())

        users_list.append(user)
        with open('{}/data/users.json'.format("."), 'w') as f:
            json.dump({"users": users_list}, f, indent=3)
            
        return user


@app.route("/users/<userId>", methods=['DELETE'])
def deleteUserById(userId):
    user = readById(userId)
    if not isinstance(user, dict):
        return "user pas trouvé"
    else:
        users_list = read()
        users_list.remove(user)
        with open('{}/data/users.json'.format("."), 'w') as f:
            json.dump({"users": users_list}, f, indent=3)
        return users_list


if __name__ == "__main__":
   print("Server running in port %s"%(PORT))
   app.run(host=HOST, port=PORT)
