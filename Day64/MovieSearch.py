import os

import requests

TMDB_API_URL = "https://api.themoviedb.org/3"
TMDB_POSTER_URL = "https://image.tmdb.org/t/p/w500"
REQUEST_TIMEOUT_SECONDS = 10


class MovieSearchError(Exception):
    """
    Raised with a message for the user when TMDB cannot provide the requested data.
    """


class MovieSearch:
    """
    Finds films with the TMDB API.
    """

    def __init__(self):
        """
        Reads the TMDB API key from the environment.
        """
        self.api_key = os.environ.get("TMDB_API_KEY")

    def _get_response(self, endpoint, **parameters):
        """
        Sends a request to TMDB and turns every failure into a friendly message.

        Args:
            endpoint (str): The path of the TMDB endpoint, such as "/search/movie".
            **parameters: The query parameters to send along with the API key.

        Returns:
            dict: The JSON response from TMDB.
        """
        if not self.api_key:
            raise MovieSearchError("The TMDB API key is missing. Set TMDB_API_KEY and restart the app.")
        try:
            response = requests.get(url=f"{TMDB_API_URL}{endpoint}", params={"api_key": self.api_key, **parameters},
                                    timeout=REQUEST_TIMEOUT_SECONDS)
            if response.status_code == 401:
                raise MovieSearchError("TMDB did not accept the API key. Check TMDB_API_KEY and restart the app.")
            response.raise_for_status()
            return response.json()
        # Some internet providers block TMDB, which shows up as a timeout or a connection error.
        except (requests.Timeout, requests.ConnectionError) as error:
            raise MovieSearchError("TMDB could not be reached. Your internet provider may be blocking it, "
                                   "so try again later or use another network.") from error
        except requests.RequestException as error:
            raise MovieSearchError("TMDB could not answer this request. Please try again later.") from error

    def search_by_title(self, title):
        """
        Searches for films with a matching title.

        Args:
            title (str): The title to search for.

        Returns:
            list: Details of each matching film.
        """
        response = self._get_response(endpoint="/search/movie", query=title)
        return [self._get_details(result) for result in response.get("results", [])]

    def find_by_id(self, tmdb_id):
        """
        Fetches one film by its TMDB ID.

        Args:
            tmdb_id (int): The ID of the film on TMDB.

        Returns:
            dict: Details of the film.
        """
        return self._get_details(self._get_response(endpoint=f"/movie/{tmdb_id}"))

    @staticmethod
    def _get_details(result):
        """
        Picks the details the website needs, as TMDB may leave out the date, the poster or the description.

        Args:
            result (dict): A film as returned by TMDB.

        Returns:
            dict: The film's tmdb_id, title, year, description and image_url. The year and image_url may be None.
        """
        release_date = result.get("release_date")
        poster_path = result.get("poster_path")
        return {
            "tmdb_id": result["id"],
            "title": result["title"],
            "year": int(release_date[:4]) if release_date else None,
            "description": result.get("overview") or "No description available.",
            "image_url": f"{TMDB_POSTER_URL}{poster_path}" if poster_path else None
        }
