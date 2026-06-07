from fastapi import APIRouter, HTTPException, Request

from app.exceptions import CustomExceptionA, CustomExceptionB

router = APIRouter(prefix="/test", tags=["error tests"])


@router.get("/a/{value}")
async def trigger_a(value: int) -> dict[str, str]:
    if value < 0:
        raise CustomExceptionA("Value cannot be negative (CustomA)")
    return {"message": f"OK, value={value}"}


@router.get("/b/{item_id}")
async def trigger_b(item_id: int) -> dict[str, str]:
    if item_id > 100:
        raise CustomExceptionB(f"Item {item_id} not found")
    return {"message": f"Item {item_id} exists"}


@router.get("/boom")
async def boom() -> None:
    raise RuntimeError("Unexpected internal error")


@router.post("/echo")
async def echo(request: Request) -> dict:
    return await request.json()


@router.get("/http/{status_code}")
async def trigger_http_exception(status_code: int) -> None:
    raise HTTPException(status_code=status_code, detail=f"HTTP error {status_code}")
