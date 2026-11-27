# UE-AD-A1-MIXTE

Application de cinéma en micro-services, avec une architecture **mixte** : REST et GraphQL.

| Service  | Rôle                                   | Protocole | Port | Données                  |
|----------|----------------------------------------|-----------|------|--------------------------|
| movie    | Films et acteurs                       | GraphQL   | 3001 | `movie/data/*.json`      |
| booking  | Réservations des utilisateur·rices     | GraphQL   | 3201 | `booking/data/bookings.json` |
| schedule | Films programmés à chaque date         | REST      | 3202 | `schedule/data/times.json` |
| user     | Utilisateur·rices                      | REST      | 3004 | MongoDB (initialisée depuis `user/data/users.json`) |
| mongo    | Base de données de user                | —         | 27017 | volume `mongo_data`     |

Quand on crée une réservation, **booking** vérifie trois choses :
- que l'utilisateur·rice existe, auprès de **user** en REST ;
- que le film existe, auprès de **movie** en GraphQL ;
- que le film est programmé à cette date, auprès de **schedule** en REST.

## Lancer le projet

Il faut **Docker Desktop** lancé. Depuis WSL, activez *Settings → Resources → WSL Integration*.

```bash
docker compose up --build    # construit et lance tous les services
docker compose up -d         # lance en arrière-plan
docker compose ps            # état des services
docker compose logs -f booking
docker compose down          # arrête tout
docker compose down -v       # arrête et vide MongoDB
```

Le code de chaque service est monté en volume. Après une modification du code, `docker compose restart <service>` suffit. Il faut relancer avec `--build` seulement si `requirements.txt` ou un Dockerfile change.

> Les fichiers JSON sont aussi montés : les requêtes modifient les vrais fichiers. Pour les remettre à l'état d'origine :
> `git checkout booking/data movie/data schedule/data`

## Tester

Les requêtes GraphQL s'envoient en `POST` sur `/graphql`. Dans Insomnia ou Postman, choisissez le type de body **GraphQL**.

### movie (GraphQL, `http://localhost:3001/graphql`)

| Opération | Type |
|---|---|
| `get_movies` | Query |
| `get_movie_by_id(_id)` | Query |
| `create_movie(title, rating, director)` | Mutation |
| `update_movie(_id, title?, rating?, director?)` | Mutation |
| `delete_movie_by_id(_id)` | Mutation |

```graphql
query {
  get_movie_by_id(_id: "39ab85e5-5e8e-4dc5-afea-65dc368bd7ab") {
    id title rating director
    actors { firstname lastname }
  }
}
```

### booking (GraphQL, `http://localhost:3201/graphql`)

| Opération | Type |
|---|---|
| `get_bookings_by_user_id(userid)` | Query |
| `create_booking(userid, _date, _movie_id)` | Mutation |
| `delete_booking_by_user_id_and_date(userid, date)` | Mutation |

```graphql
mutation {
  create_booking(
    userid: "chris_rivers"
    _date: "20151130"
    _movie_id: "720d006c-3a57-4b6a-b18f-9b713b073f3c"
  ) {
    userid
    dates { date movies }
  }
}
```

Si l'on supprime la dernière date d'une réservation, toute la réservation est supprimée.

### schedule (REST, `http://localhost:3202`)

| Méthode | Route | Body |
|---|---|---|
| GET | `/times` | — |
| GET | `/times/<date>` | — |
| POST | `/times` | `{"date": "20260101", "movies": ["<movie_id>"]}` |
| DELETE | `/times/<date>` | — |

### user (REST, `http://localhost:3004`)

| Méthode | Route | Body |
|---|---|---|
| GET | `/users` | — |
| GET | `/users/<id>` | — |
| POST | `/users` | `{"id": "jane_doe", "name": "Jane Doe", "last_active": 1700000000}` |
| PUT | `/users/<id>` | `{"name": "Jane D."}` |
| DELETE | `/users/<id>` | — |

Un `POST` avec un id déjà existant renvoie **409**.

### Exemple en ligne de commande

```bash
curl -s -X POST http://localhost:3201/graphql -H "Content-Type: application/json" \
  -d '{"query":"{ get_bookings_by_user_id(userid: \"garret_heaton\") { userid dates { date movies } } }"}'
```

## Structure

```
.
├── docker-compose.yml
├── requirements.txt        # dépendances communes à tous les services
├── movie/      movie.py, movie.graphql, resolvers.py, data/
├── booking/    booking.py, booking.graphql, resolvers.py, data/
├── schedule/   schedule.py, data/
└── user/       user.py, data/
```

Dans un service GraphQL :
- `*.graphql` déclare le schéma ;
- `resolvers.py` contient les fonctions qui calculent les réponses ;
- `<service>.py` démarre Flask et relie chaque champ du schéma à sa fonction avec `set_field`.
