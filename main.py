from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import os
from dotenv import load_dotenv
import uvicorn

# Load environment variables
load_dotenv()

# Import our simulation and analysis classes
from src.simulation import ManufacturingSimulation
from src.llm_analyzer import LLMAnalyzer

app = FastAPI()

# Serve static files (frontend) from the 'static' directory
app.mount("/static", StaticFiles(directory="static"), name="static")

class SimParams(BaseModel):
    machine_downtime_days: int = 0
    supplier_delay_days: int = 0
    demand_spike_pct: float = 0.0
    worker_absenteeism_pct: float = 0.0
    defect_rate_pct: float = 0.0
    logistics_delay_days: int = 0

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

@app.post("/api/simulate")
async def simulate(params: SimParams, request: Request):
    # Ensure data files exist
    if not os.path.exists(os.path.join(DATA_DIR, "machines.csv")):
        raise HTTPException(status_code=400, detail="Synthetic data not generated. Run generate_synthetic_data.py first.")

    sim = ManufacturingSimulation(DATA_DIR)
    results = sim.run(
        machine_downtime_days=params.machine_downtime_days,
        supplier_delay_days=params.supplier_delay_days,
        demand_spike_pct=params.demand_spike_pct,
        worker_absenteeism_pct=params.worker_absenteeism_pct,
        defect_rate_pct=params.defect_rate_pct,
        logistics_delay_days=params.logistics_delay_days,
    )

    # Convert DataFrame → JSON-serialisable list of records (numpy types break FastAPI)
    results["daily_logs"] = results["daily_logs"].to_dict(orient="records")

    # Load API key from env (hidden from UI)
    api_key = os.getenv("NVIDIA_API_KEY")
    analyzer = LLMAnalyzer(api_key=api_key)
    analysis = analyzer.generate_analysis(
        scenario_inputs=params.dict(),
        simulation_results=results
    )

    return {"results": results, "analysis": analysis}

# Root endpoint serves the main page
@app.get("/")
async def root():
    with open(os.path.join("static", "index.html"), "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
