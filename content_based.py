

def build_user_vector(user_id, ratings, movies):
    #builds the user's taste profile: one score per genre they have rated,
    #each score being the total of their ratings in that genre.
    #keep only ratings made by this user
    user_ratings = ratings[ratings["userId"] == user_id]

    #one row for each genre of each movie
    movie_genre = movies[["movieId", "genres"]].explode("genres")

    #attach the genres to the user's ratings using their shared movieId
    user_genres = user_ratings.merge(movie_genre, on = "movieId")

    #value has no usable genre information
    user_genres = user_genres[
        user_genres["genres"] != "(no genres listed)"
    ]

    #add up the users ratings within each genre
    user_vector = user_genres.groupby("genres")["rating"].sum()

    return user_vector

def score_movies(user_vector, movies):
    #turns a taste profile into a score for every movie in the catalog:
    #each of a movie's genres adds the user's score for it, summed per movie.
    #one row per movie and genre
    movie_genres = movies[["movieId", "genres"]].explode("genres")

    #look up user preference score for each genre
    movie_genres["genre_score"]  = movie_genres["genres"].map(user_vector)

    #genres missing from the user vector contribute zero
    movie_genres["genre_score"] = movie_genres["genre_score"].fillna(0)

    #add genre scores for each movie
    movie_scores = movie_genres.groupby("movieId")["genre_score"].sum()

    return movie_scores

if __name__ == "__main__":
    import pandas as pd
    from load_data import load_movies, load_ratings

    fake_movies = pd.DataFrame({
        "movieId": [1, 2, 3, 4, 5, 6],
        "genres": [["Horror"], ["Horror"], ["Comedy"], ["Drama"],
                   ["(no genres listed)"], ["Comedy", "Drama"]],
    })
    fake_ratings = pd.DataFrame({
        "userId": [7, 7, 7, 7, 7, 8],
        "movieId": [1, 2, 3, 4, 5, 6],
        "rating": [5.0, 2.0, 4.0, 3.0, 5.0, 5.0],
    })


    # The whiteboard example: another user's rating and missing genres
    # must not contribute to user 7's vector.
    result = build_user_vector(7, fake_ratings, fake_movies)
    expected = {"Horror": 7.0, "Comedy": 4.0, "Drama": 3.0}
    assert result.to_dict() == expected, f"Got {result.to_dict()}, expected {expected}"
    print("TEST 1 - whiteboard vector: PASS")

    result = build_user_vector(999999, fake_ratings, fake_movies)
    assert result.empty, f"Expected an empty vector, got {result}"
    print("TEST 2 - unknown user: PASS")

    movies = load_movies()
    ratings = load_ratings()
    print("TEST 3 - real user 1:")
    print(build_user_vector(1, ratings, movies))

