import json
import requests

bookings = json.load(open('./data/bookings.json'))['bookings']

PORT_USER = 3200
PORT_SCHEDULE = 3300
PORT_MOVIE = 3001

def get_user_by_id_query(user_id):
    return f"""
    query {{
      get_user_by_id(_id: "{user_id}") {{
        firstname
        lastname
      }}
}
"""

def get_bookings_by_user_id(userId):
    bookings_list = bookings
    try:
        requests.post(f"http://<PORT_USER>/graphql",json={'query': get_user_by_id_query(userId)})
    except requests.RequestException:
        raise Exception("Cet utilisateur.rice n'existe pas")
    for booking in bookings_list:
        if booking["userid"] == userId:
            return booking
    raise Exception("Cet utilisateur.rice n'a aucune réservation")


def get_bookings(_, info, userId):
    try:
        user_response = 
        requests.post(f"http://<PORT_USER>/graphql",json={'query': get_user_by_id_query(userId)}).json()
    except requests.RequestException:
        raise Exception("Connexion avec l'API impossible")

    if user_response.get('id') == "admin":
        return read()
    else:
        raise ForbiddenException("L'accès à cette ressource est interdit pour cet utilisateur")


def getBookingByUserId(_, info, userId):
    return readByUserId(userId)


def createBooking(_, info, userId, date, movieId):
    data = requests.request.get_json()

    user_id = data.get('userid')
    date = data.get('dates')[0]["date"]
    movie_id = data.get('dates')[0]["movies"][0]

    does_user_exist = readByUserId(user_id)
    if isinstance(does_user_exist, str):
        return does_user_exist

    try:
        schedule_response = requests.post(f"http://<PORT_SCHEDULE>/graphql",json={'query': get_schedule_by_date_query(date)}).json()
        requests.post(f"http://<PORT_MOVIE>/graphql",json={'query': get_movie_by_id_query(movie_id)}).json()
    except requests.RequestException:
        return "Connexion avec l'API impossible", 503

    schedule_movies = schedule_response.get('movies', [])
    if movie_id not in schedule_movies:
        raise Exception("Le film {movie_id} n'est pas disponible à la date {date}")
    else:
        booking_already_exists = readByUserId(user_id)
        if not isinstance(booking_already_exists, str):
            bookings_list = read()
            bookings_list.remove(booking_already_exists)
            # vérifie si la date est déjà présente dans les réservations sinon renvoie none
            booking_date = next(
                (date_entry for date_entry in booking_already_exists["dates"]
                 if date_entry["date"] == date),
                None
            )
            # si la date n'existe pas on la rajoute
            if booking_date is None:
                booking_already_exists["dates"].append({
                    "date": date,
                    "movies": [movie_id]
                })
            # si la date existe mais que le film n'est pas encore réservé on l'ajoute
            elif movie_id not in booking_date["movies"]:
                booking_date["movies"].append(movie_id)

            bookings_list.append(booking_already_exists)
            with open(BOOKINGS_FILE, 'w') as f:
                json.dump({"bookings": bookings_list}, f, indent=3)
        else:
            new_booking = {
            "userid": user_id,
            "dates": [{"date": date, "movies": [movie_id]}]
            }
            write(new_booking)

    bookings_list = bookings
    return bookings_list


def deleteBookingByUserId(_, info, userId):
    bookings_list = read()
    if userId not in [booking["userid"] for booking in bookings_list]:
        raise Exception("Cet utilisateur.rice n'a aucune réservation")
    for booking in bookings_list:
        if booking["userid"] == userId:
            bookings_list.remove(booking)
            break
    with open(BOOKINGS_FILE, 'w') as f:
        json.dump({"bookings": bookings_list}, f, indent=3)
    return bookings_list