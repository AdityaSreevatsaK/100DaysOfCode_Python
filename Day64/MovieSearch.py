import os

import requests

TMDB_API_URL = "https://api.themoviedb.org/3"
TMDB_POSTER_URL = "https://image.tmdb.org/t/p/w500"


class MovieSearchError(Exception):
    """Raised with a message for the user when TMDB cannot provide the requested data."""


class MovieSearch:
    """Finds films with the TMDB API."""

    def __init__(self):
        self.api_key = os.environ.get("TMDB_API_KEY")

    def get_response(self, endpoint, query=None):
        """Sends a request to TMDB and turns every failure into a friendly message."""
        if not self.api_key:
            raise MovieSearchError("The TMDB API key is missing. Set TMDB_API_KEY and restart the app.")
        try:
            response = requests.get(url=f"{TMDB_API_URL}{endpoint}", params={"api_key": self.api_key, "query": query},
                                    timeout=10)
            if response.status_code == 401:
                raise MovieSearchError("TMDB did not accept the API key. Check TMDB_API_KEY and restart the app.")
            response.raise_for_status()
            return response.json()
        # Some internet providers block TMDB, which shows up as a timeout or a connection error.
        except (requests.Timeout, requests.ConnectionError):
            raise MovieSearchError("TMDB could not be reached. Your internet provider may be blocking it, "
                                   "so try again later or use another network.")
        except requests.RequestException:
            raise MovieSearchError("TMDB could not answer this request. Please try again later.")

    def search_by_title(self, title):
        """Returns the details of every film with a matching title."""
        response = self.get_response(endpoint="/search/movie", query=title)
        return [self.get_details(result) for result in response["results"]]

    def find_by_id(self, tmdb_id):
        """Returns the details of one film."""
        return self.get_details(self.get_response(endpoint=f"/movie/{tmdb_id}"))

    def get_details(self, result):
        """Picks the details the website needs, as TMDB may leave out the date, the poster or the description."""
        release_date = result.get("release_date")
        poster_path = result.get("poster_path")
        return {
            "tmdb_id": result["id"],
            "title": result["title"],
            "year": int(release_date[:4]) if release_date else None,
            "description": result.get("overview") or "No description available.",
            "image_url": f"{TMDB_POSTER_URL}{poster_path}" if poster_path else None
        }
