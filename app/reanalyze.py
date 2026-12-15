import asyncio

from .services.reanalyze import run

if __name__ == "__main__":
    asyncio.run(run())
