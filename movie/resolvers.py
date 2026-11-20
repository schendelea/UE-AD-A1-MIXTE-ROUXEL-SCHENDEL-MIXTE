import json

movies = json.load(open('./data/movies.json'))['movies']
actors = json.load(open('./data/actors.json'))['actors']


def readById(movieId):
    movies_list = movies
    for movie in movies_list:
        if movie["id"] == movieId:
            return movie


def write(new_movie):
    with open('./data/movies.json', 'r+') as f:
        m = json.load(f)['movies']
        m.append(new_movie)
        json.dump(m, indent=4)
        print("ok")
    

def get_movies(_, info):
    return movies

def get_movie_with_id(_, info, _id):
    for movie in movies:
        if movie['id'] == _id:
            return movie
    return None

def delete_movie_with_id(_, info, _id):
    new_movies_list = []
    for movie in movies:
        if movie['id'] != _id:
            new_movies_list.append(movie)
            write(new_movies_list)
    return None


def resolve_actors_in_movie(movie, info):
    movie_id = movie['id']
    return [actor for actor in actors if movie_id in actor['films']]

def resolve_films_in_actor(actor, info):
    return [movie for movie in movies if movie['id'] in actor['films']]