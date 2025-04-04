# algo-trial

## Description
Provides an API for basic backtesting strategies.

## Installation
```bash
# Create a virtual environment and activate
pip install -r requirements.txt
```

## Run
```bash
python main.py
```

## Test API endpoints
```bash
cd tests
pytest --ignore=test_rate_limiter.py -v
```

## Test Rate Limiter
```bash
cd tests
USES_RATE_LIMITER=true pytest test_rate_limiter.py -v
```

## Run tests with coverage
```bash
cd tests
coverage run -m pytest --ignore=test_rate_limiter.py -v
```

### View test coverage report
```bash
coverage report -m
```
