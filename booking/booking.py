from ariadne import graphql_sync, make_executable_schema, load_schema_from_path, ObjectType, QueryType, MutationType
from flask import Flask, request, jsonify, make_response

import resolvers as r

PORT = 3201
HOST = '0.0.0.0'
app = Flask(__name__)

# todo create elements for Ariadne
type_defs = load_schema_from_path('booking.graphql')

query = QueryType()
mutation = MutationType()


query.set_field('get_bookings_by_user_id', r.get_bookings_by_user_id)
query.set_field('get_all_bookings', r.get_all_bookings)
mutation.set_field('create_booking', r.create_booking)
mutation.set_field('delete_booking_by_user_id_and_date', r.delete_booking_by_user_id_and_date)

# compile le schéma exécutable
schema = make_executable_schema(type_defs, query, mutation)



# root message
@app.route("/", methods=['GET'])
def home():
    return make_response("<h1 style='color:blue'>Welcome to the Booking service!</h1>",200)

# graphql entry points
@app.route('/graphql', methods=['POST'])
def graphql_server():
    data = request.get_json()
    success, result = graphql_sync(schema, data, context_value=request, debug=app.debug)
    status_code = 200 if success else 400
    return jsonify(result), status_code

if __name__ == "__main__":
    print("Server running in port %s"%(PORT))
    app.run(host=HOST, port=PORT)