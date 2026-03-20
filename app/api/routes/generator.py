import json
from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.concurrency import run_in_threadpool
from loguru import logger
from db import SessionLocal
from models.log import RequestLog
from models.generation import (
    HealthResponse,
    LLMResponse
)
from services.generate import LLMHandler as model

router = APIRouter()


def get_llm_response(user_query):
    return model.generate(user_query)

def translate_user_message(user_query):
    return model.generate(f'''You are an expert translator who translates text from english to french and only return translated text. Translate below user text.
    
    user_text: {user_query}''')


@router.post(
    "/generate",
    response_model=LLMResponse,
    name="generate:get-data",
)
async def generate(data_input: str):
    if not data_input:
        raise HTTPException(status_code=404, detail="'data_input' argument invalid!")
    try:
        llm_response = await run_in_threadpool(get_llm_response, data_input)
    except Exception as err:
        raise HTTPException(status_code=500, detail=f"Exception: {err}") from err

    response = LLMResponse(
        response=llm_response
    )

    try:
        with SessionLocal() as db:
            db.add(
                RequestLog(
                    request=data_input,
                    response=json.dumps(response.model_dump()),
                )
            )
            db.commit()
    except Exception:
        logger.exception("failed to log request")

    return response


@router.get(
    "/health",
    response_model=HealthResponse,
    name="health:get-data",
)
async def health():
    try:
        test_input = "Who are you ? describe in at most 10 words."
        await run_in_threadpool(get_llm_response, test_input)
        return HealthResponse(status=True)
    except Exception:
        raise HTTPException(status_code=404, detail="Unhealthy")

@router.post(
    "/translate",
    response_model=LLMResponse,
    name="translate:get-data",
)
async def translate(data_input: str):
    if not data_input:
        raise HTTPException(status_code=404, detail="'data_input' argument invalid!")
    try:
        llm_response = await run_in_threadpool(translate_user_message, data_input)
    except Exception as err:
        raise HTTPException(status_code=500, detail=f"Exception: {err}") from err

    response = LLMResponse(
        response=llm_response
    )

    try:
        with SessionLocal() as db:
            db.add(
                RequestLog(
                    request=data_input,
                    response=json.dumps(response.model_dump()),
                )
            )
            db.commit()
    except Exception:
        logger.exception("failed to log request")

    return response