
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from datetime import date
from simulation_impact import simulate_change
from history import (
    initialize_db,
    save_report,
    list_reports,
    get_report
)

from pipeline import process_notice


class NoticeRequest(BaseModel):
    notice_text: str = Field(
        min_length=20,
        description="Supplier notice in natural language"
    )

class SimulationRequest(BaseModel):

    supplier_id: str = Field(
        pattern=r"^SUP-[0-9]+$"
    )

    product_id: str = Field(
        pattern=r"^[A-Z0-9]+-[A-Z0-9]+$"
    )

    old_pack_size: int = Field(gt=0)

    new_pack_size: int = Field(gt=0)

    effective_date: date

@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_db()
    yield


app = FastAPI(
    title="PackShift AI",
    description="Supplier Change Impact Intelligence API",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/")
def home():
    return {
        "application": "PackShift AI",
        "status": "running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


@app.post("/process-notice")
def process_supplier_notice(request: NoticeRequest):

    try:
        report = process_notice(request.notice_text)

        report_id = save_report(report)

        return {
            "success": True,
            "report_id": report_id,
            "report": report
        }

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Internal processing error."
        )


@app.get("/reports")
def reports_history():

    return {
        "reports": list_reports()
    }


@app.get("/reports/{report_id}")
def get_historical_report(report_id: int):

    report = get_report(report_id)

    if report is None:
        raise HTTPException(
            status_code=404,
            detail="Report not found"
        )

    return report

@app.post("/simulate-change")
def simulate_packaging_change(
    request: SimulationRequest
):

    try:

        report = simulate_change(
            supplier_id=request.supplier_id,
            product_id=request.product_id,
            old_pack_size=request.old_pack_size,
            new_pack_size=request.new_pack_size,
            effective_date=(
                request.effective_date.isoformat()
            )
        )

        return {
            "success": True,
            "mode": "SIMULATION",
            "report": report
        }

    except ValueError as error:

        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    except Exception:

        raise HTTPException(
            status_code=500,
            detail="Simulation processing failed."
        )
