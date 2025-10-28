from fastapi import status
from fastapi.responses import JSONResponse

def validate_core_fields(country: dict):
    if not 'name' in country:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                'error': 'Validation failed',
                'details': {
                    'name': 'is required'
                }
            }
        )
    if not 'population' in country:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                'error': 'Validation failed',
                'details': {
                    'population': 'is required'
                }
            }
        )
    