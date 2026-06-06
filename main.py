import uvicorn
from src import app
from src.observability.otel import setup_otel

setup_otel()
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
