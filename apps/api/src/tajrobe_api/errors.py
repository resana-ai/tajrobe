"""One refusal: an HTTP status, a stable ``code`` the web app translates, and an English detail."""

from fastapi import HTTPException


class Problem(HTTPException):
    def __init__(self, status: int, code: str, detail: str) -> None:
        super().__init__(status, detail)
        self.code = code


def not_found(what: str) -> Problem:
    return Problem(404, "not_found", f"{what} not found")
