import json

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.api.routes import generator
from app.db import Base
from app.models.log import RequestLog


@pytest.fixture
def anyio_backend():
    return "asyncio"

@pytest.mark.anyio
async def test_predict_logs_request_response(monkeypatch):
    engine = create_engine("sqlite:///:memory:")
    TestingSessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
    # RequestLog uses a different Base when app runs with PYTHONPATH=app; create its table explicitly
    Base.metadata.create_all(bind=engine)
    monkeypatch.setattr(generator, "SessionLocal", TestingSessionLocal)
    monkeypatch.setattr(generator, "get_llm_response", lambda data: '2')

    data = "What is 1 + 1 ?. Only output the numerical answer."
    # print(RequestLog.metadata.tables.keys())
    response = await generator.generate(data)
    assert response.response == '2'

    db = TestingSessionLocal()
    logs = db.query(RequestLog).all()
    assert len(logs) == 1
    log = logs[0]
    assert log.request == data
    assert json.loads(log.response) == response.model_dump()
    db.close()
