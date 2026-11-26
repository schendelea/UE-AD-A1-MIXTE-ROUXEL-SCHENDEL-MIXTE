import json
import requests

BOOKINGS_FILE = './data/bookings.json'
bookings = json.load(open(BOOKINGS_FILE))['bookings']

URL_USER = os.getenv("URL_USER", "http://localhost:3004")        # REST
URL_MOVIE = "http://localhost:3001/graphql"  # GraphQL
URL_SCHEDULE = "http://localhost:3202"       # REST


def read():
    return bookings

def readByUserId(userid):
    for booking in bookings:
        if booking["userid"] == userid:
            return booking
    return "Cet utilisateur.rice n'a aucune réservation"

def write(new_booking):
    bookings.append(new_booking)
    with open(BOOKINGS_FILE, 'w') as f:
        json.dump({"bookings": bookings}, f, indent=3)

def get_movie_by_id_query(movie_id):
    return f'{{ get_movie_by_id(_id: "{movie_id}") {{ id }} }}'


def get_bookings_by_user_id(_, info, userid):
    bookings_list = bookings
    try:
        user_response = requests.get(f"{URL_USER}/users/{userid}")
    except requests.RequestException:
        raise Exception("Connexion avec l'API impossible")
    if user_response.status_code != 200:
        raise Exception("Cet utilisateur.rice n'existe pas")
    for booking in bookings_list:
        if booking["userid"] == userid:
            return booking
    raise Exception("Cet utilisateur.rice n'a aucune réservation")


def create_booking(_, info, userid, _date, _movie_id):
    user_id, date, movie_id = userid, _date, _movie_id

    try:
        user_response = requests.get(f"{URL_USER}/users/{user_id}")
        movie_response = requests.post(URL_MOVIE, json={'query': get_movie_by_id_query(movie_id)}).json()
        schedule_response = requests.get(f"{URL_SCHEDULE}/times/{date}")
    except requests.RequestException:
        raise Exception("Connexion avec l'API impossible")

    if user_response.status_code != 200:
        raise Exception("Cet utilisateur.rice n'existe pas")

    if schedule_response.status_code != 200:
        raise Exception(f"Aucune séance trouvée à la date {date}")

    if movie_id not in schedule_response.json().get("movies", []):
        raise Exception(f"Le film {movie_id} n'est pas disponible à la date {date}")

    if not movie_response.get("data", {}).get("get_movie_by_id"):
        raise Exception(f"Le film {movie_id} n'existe pas")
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
            return booking_already_exists
        else:
            new_booking = {
            "userid": user_id,
            "dates": [{"date": date, "movies": [movie_id]}]}

            write(new_booking)
            return new_booking

    # bookings_list = bookings
    # return bookings_list


def delete_booking_by_user_id_and_date(_, info, userid, date):
    bookings_list = read()
    if userid not in [booking["userid"] for booking in bookings_list]:
        raise Exception("Cet utilisateur.rice n'a aucune réservation")
    for booking in bookings_list:
        if booking["userid"] == userid:
            booking["dates"] = [x for x in booking["dates"] if x["date"] != date]
            break
    with open(BOOKINGS_FILE, 'w') as f:
        json.dump({"bookings": bookings_list}, f, indent=3)
    return booking
   