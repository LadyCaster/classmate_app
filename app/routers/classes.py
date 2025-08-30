from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def get_classes():
    """Get all classes - placeholder"""
    return {"message": "Classes endpoint - coming soon"}
