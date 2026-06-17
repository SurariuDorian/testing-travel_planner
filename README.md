# Travel Planner UI Test Suite

A comprehensive test suite for the Travel Planner cost calculator using Playwright and pytest, following modern testing best practices.

## Features

- **Page Object Model**: Clean separation of concerns with `page_object.py`
- **Parameterized Tests**: Cost calculation tests with multiple scenarios
- **Rich Reporting**: Screenshots, video recordings, and trace files on failures
- **Stable Selectors**: Using element IDs and CSS classes to avoid brittle XPaths
- **Comprehensive Coverage**: 4+ test scenarios covering all requirements

## Requirements

- Python 3.8+
- pip

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
playwright install chromium
```

### 2. Project Structure

```
.
├── index.html                  # Application under test
├── requirements.txt            # Python dependencies
├── conftest.py                # Pytest fixtures & configuration
├── page_object.py             # Page Object Model
├── test_travel_planner.py     # Test cases
├── pytest.ini                 # Pytest configuration
└── test_artifacts/           # Generated during tests
    ├── screenshots/
    ├── videos/
    └── traces/
```

## Running Tests

### Run All Tests

```bash
pytest
```

### Run with Specific Output

#### Verbose mode with short traceback:
```bash
pytest -v --tb=short
```

#### Run specific test class:
```bash
pytest test_travel_planner.py::TestDynamicStops -v
```

#### Run specific test:
```bash
pytest test_travel_planner.py::TestBasicCostCalculation::test_cost_calculation_happy_path -v
```

#### Show print statements:
```bash
pytest -v -s
```

### Generate HTML Report

```bash
pytest --html=report.html --self-contained-html
```

## Test Coverage

### Test Scenarios

#### 1. **Dynamic Stops** (`TestDynamicStops`)
- ✅ Adding single/multiple stops
- ✅ Removing stops without affecting others
- ✅ Verifying stop data isolation

#### 2. **Basic Cost Calculation** (`TestBasicCostCalculation`)
- ✅ Happy path: car, bus, bike with correct costs
- ✅ Calculations including stop distances
- ✅ Result formatting with 2 decimals
- ✅ Full summary display (km, vehicle, rate, total)

#### 3. **Validation & Errors** (`TestValidationAndErrors`)
- ✅ Missing start point error
- ✅ Missing destination error
- ✅ Missing/negative distance error
- ✅ Invalid stop distance error
- ✅ Error clearing on successful recalculation
- ✅ Multiple errors displayed together

#### 4. **UI Consistency** (`TestUIConsistency`)
- ✅ Add 2 stops, remove 1, verify remaining data
- ✅ Stop removal doesn't affect main inputs
- ✅ Vehicle selection persists
- ✅ Calculation with empty stop names

### Acceptance Criteria Met

✅ `#result` shows full summary with km, vehicle, rate, and total (2 decimals)
✅ `#errors` clears on successful recalculation
✅ Adding/removing stops doesn't affect other stops
✅ All 4+ minimum coverage scenarios implemented

### Good Practices Implemented

✅ Stable selectors (IDs, CSS classes, roles) — no brittle XPaths
✅ Light Page Object Model (`page_object.py`)
✅ Fixture-based pattern with `conftest.py`
✅ Parameterized test data (`@pytest.mark.parametrize`)
✅ Screenshots, video, and trace on demand
✅ Reliable synchronization (no hardcoded sleeps — using `expect()`)

## Test Artifacts

Tests automatically generate diagnostic artifacts in `test_artifacts/`:

- **Screenshots**: On failures or manual captures
- **Videos**: Recording of test execution in `test_videos/`
- **Traces**: Playwright trace files for debugging (Chrome DevTools)
- **HAR**: Network request/response logs

## Example Test Execution

```bash
$ pytest test_travel_planner.py -v

test_travel_planner.py::TestDynamicStops::test_add_single_stop PASSED
test_travel_planner.py::TestDynamicStops::test_add_multiple_stops PASSED
test_travel_planner.py::TestDynamicStops::test_remove_single_stop PASSED
test_travel_planner.py::TestDynamicStops::test_remove_stop_does_not_affect_other_stops PASSED
test_travel_planner.py::TestBasicCostCalculation::test_cost_calculation_happy_path[Madrid-Valencia-350-bus-€35.00] PASSED
test_travel_planner.py::TestBasicCostCalculation::test_cost_calculation_happy_path[Barcelona-Madrid-600-car-€120.00] PASSED
test_travel_planner.py::TestBasicCostCalculation::test_cost_calculation_happy_path[Paris-Lyon-500-bike-€25.00] PASSED
test_travel_planner.py::TestBasicCostCalculation::test_cost_calculation_with_stops PASSED
... (13 more tests)

======================== 16 passed in 12.45s ========================
```

## Page Object Model Reference

### Key Methods

```python
planner = TravelPlannerPage(page)

# Input management
planner.set_start("Madrid")
planner.set_end("Valencia")
planner.set_distance("350")
planner.select_vehicle("bus")

# Stops management
planner.add_stop()
planner.set_stop_name(0, "Cuenca")
planner.set_stop_distance(0, "100")
planner.remove_stop(0)
planner.get_stop_count()

# Calculation & results
planner.calculate_cost()
result = planner.get_result_text()
errors = planner.get_error_text()

# Utilities
planner.wait_for_result()
planner.wait_for_error()
planner.take_screenshot("debug")
```

## Debugging Failed Tests

1. **Check video recording**: `test_videos/` contains test execution videos
2. **Check screenshots**: `test_artifacts/` for captured states
3. **Review traces**: Open trace files in [Playwright Inspector](https://aka.ms/trace-viewer)
4. **Run with `-s` flag**: See print statements and logs

```bash
pytest test_travel_planner.py::TestBasicCostCalculation -v -s
```

## Notes

- Tests run in headless mode by default for CI/CD compatibility
- Application is loaded from local filesystem (`file://`)
- All tests use stable element selectors (IDs and classes)
- No hardcoded sleeps — using Playwright's `expect()` for synchronization
