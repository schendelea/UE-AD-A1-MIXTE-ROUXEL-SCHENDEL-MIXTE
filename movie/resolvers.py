import json
import uuid

movies = json.load(open('./data/movies.json'))['movies']
actors = json.load(open('./data/actors.json'))['actors']


def readById(movieId):
    movies_list = movies
    for movie in movies_list:
        if movie["id"] == movieId:
            return movie
    
def save_movies(movies_list):
    with open('./data/movies.json', 'w') as f:
        json.dump({"movies": movies_list}, f, indent=4)

def get_movies(_, info):
    return movies

def get_movie_by_id(_, info, _id):
    for movie in movies:
        if movie['id'] == _id:
            return movie
    return None

def create_movie(_, info, title, rating, director):
    new_movie = {
        "id": str(uuid.uuid4()),
        "title": title,
        "rating": rating,
        "director": director
    }
    movies.append(new_movie)
    save_movies(movies)
    return new_movie

def update_movie(_, info, _id, title=None, rating=None, director=None):
    for i, new in enumerate(movies):
        if new['id'] == _id:
            updated_movie = {
                "id": str(uuid.uuid4()),
                "title": title if title is not None else new['title'],
                "rating": rating if rating is not None else new['rating'],
                "director": director if director is not None else new['director']
            }
            movies[i] = updated_movie
            save_movies(movies)
            return updated_movie
    return None

def delete_movie_by_id(_, info, _id):
    deleted_movie = None
    global movies
    new_movies_list = []
    for movie in movies:
        if movie['id'] != _id:
            new_movies_list.append(movie)
        else:
            deleted_movie = movie
    save_movies(new_movies_list)
    movies = new_movies_list
    return deleted_movie


def resolve_actors_in_movie(movie, info):
    movie_id = movie['id']
    return [actor for actor in actors if movie_id in actor['films']]

def resolve_films_in_actor(actor, info):
    return [movie for movie in movies if movie['id'] in actor['films']]