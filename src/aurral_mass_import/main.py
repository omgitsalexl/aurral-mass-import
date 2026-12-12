import os
from typing import Any, Mapping

import asyncio
from httpx import AsyncClient, Timeout, HTTPError
from dotenv import load_dotenv


class Routes:
    _list: str = "/api/requests"
    _aprove: str = "/api/playlists/jobs/:jobId:/approve"

    @classmethod
    def list(cls, server: str) -> str:
        """ 
        Creates a URL to request every job on the Aurral server. 
        Returns:
            str: A fully formed URL ready for the request.
        """
        return f"{server}{cls._list}"

    @classmethod
    def approve(cls, server: str, job: str) -> str:
        """ 
        Creates a URL to approve a given job on the Aurral server. 
        Returns:
            str: A fully formed URL ready for the request.
        """
        route = cls._aprove.replace(":jobId:", job)
        return f"{server}{route}"


class Application:
    _request_delay_time: float = 0.0
    _client: AsyncClient = AsyncClient(timeout=Timeout(3.5))
    _server: str | None = None
    _key: str | None = None

    def __init__(self) -> None:
        """ Fetches the server URL and key from the environment. """
        self._server = os.getenv("SERVER")
        if type(self._server) is not str:
            raise ValueError("Unable to get the SERVER value from the environment.")
        self._server = self._server.removesuffix("/")

        self._key = os.getenv("KEY")
        if type(self._key) is not str:
            raise ValueError("Unable to get the SERVER value from the environment.")

        self._request_delay_time = float(os.getenv("DELAY_TIME", "0.0"))

    async def entry(self):
        """ Begins the application flow, and sees it to the end. """
        print("Fetching all jobs from the Aurral server.")
        jobs = await self._fetch_all_jobs()
        print("Filtering out any jobs that aren't blocked.")
        filtered_jobs = self._filter(jobs)
        if len(filtered_jobs) == 0:
            print("No jobs found matching the given status filter.")
            return

        print(f"Found a total of {len(filtered_jobs)} jobs to process.")
        await self._approve_all(filtered_jobs)
        await self._cleanup()

    async def _cleanup(self) -> None:
        """ Cleans up the connection object. """
        await self._client.aclose()

    def _request_headers(self) -> Mapping[str, str]:
        """ 
        Creates the headers for each request. Purely to reduce potential for typos. 
        Returns:
            Mapping[str, str]: A key-value mapping of header entries.
        """
        if type(self._key) is not str:
            raise ValueError("Unable to get the SERVER value from the environment.")
        
        return { "X-Api-Key": self._key }

    async def _fetch_all_jobs(self) -> Any:
        """
        Grabs all the current jobs from the Aurrarl server, and returns a JSON object.
        Returns:
            Any: Every job currently on the server.
        """
        if type(self._server) is not str:
            raise ValueError("Unable to get the SERVER value from the environment.")

        response = await self._client.get(Routes.list(self._server), headers=self._request_headers())
        response.raise_for_status()
        return response.json()

    def _filter(self, jobs: Any, for_status: str = "blocked") -> list:
        """
        Creates a new list filtering out any jobs that don't match a given status.
        Parameters:
            jobs (Any): A JSON object containing the Aurral jobs.
            for_status (str): The status of the jobs you're looking to get back.
        Returns:
            (list(Any)): A filtered list of Aurral jobs.
        """
        return list(filter(lambda job: job["status"] == for_status, jobs))

    async def _approve_all(self, jobs: Any) -> None:
        """
        Sends a request off to Aurral for each job, approving the blocked track.
        Parameters:
           jobs (Any): A JSON object containing the blocked Aurral jobs.
        """
        async def _try_approve(job: Any) -> bool:
            if type(self._server) is not str:
                raise ValueError("Unable to get the SERVER value from the environment.")
            
            try:
                print(f"Processing job: {job["jobId"]}")
                response = await self._client.post(Routes.approve(self._server, job["jobId"]), headers=self._request_headers())
                response.raise_for_status()
                return response.json()["success"] == "true"
            except (HTTPError, ValueError) as error:
                print(f"Error approving job {job["jobId"]}\n{type(error).__name__} - {error}")
                return False

        total_jobs: int = len(jobs)
        approved_jobs: int = 0
        failed_jobs: int = 0
        for job in jobs:
            result = await _try_approve(job)
            if result:
                approved_jobs += 1
            else:
                failed_jobs += 1

            await asyncio.sleep(self._request_delay_time)

        print(f"Processed a total of {total_jobs} jobs.")
        print(f"Successfully approved {approved_jobs}, and had {failed_jobs} failed jobs.")


def main():
    load_dotenv()
    app: Application = Application()
    try:
        asyncio.run(app.entry())
    except KeyboardInterrupt:
        return 0
    except Exception as error:
        print(f"An uncaught error was experienced: {type(error).__name__} - {error}")
    finally:
        print("Process has ended.")
