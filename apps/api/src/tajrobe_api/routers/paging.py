"""Where a list goes on: each list route answers a page of its newest rows, and ``offset`` reads the next one."""

from typing import Annotated

from fastapi import Query

Offset = Annotated[int, Query(ge=0, le=100_000)]
