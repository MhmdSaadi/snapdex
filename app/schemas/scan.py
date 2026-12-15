from pydantic import BaseModel


class ScanOut(BaseModel):
    scanning: bool
