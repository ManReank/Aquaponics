from fastapi import APIRouter, HTTPException

from app.schemas.device import DeviceStatus
from app.services import device as device_service

router = APIRouter(prefix="/devices", tags=["Devices"])


@router.get("", response_model=list[DeviceStatus])
def list_devices():
    return device_service.list_devices()


@router.get("/{device_id}", response_model=DeviceStatus)
def get_device(device_id: str):
    result = device_service.get_device(device_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Device not found")
    return result
