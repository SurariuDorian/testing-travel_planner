"""
Test suite for Travel Planner cost calculator.

Covers:
1. Dynamic stops management
2. Basic cost calculations
3. Validation and error handling
4. UI consistency across interactions
"""
import pytest
from page_object import TravelPlannerPage


@pytest.fixture
def planner(page):
    """Create a TravelPlannerPage instance."""
    return TravelPlannerPage(page)


class TestDynamicStops:
    """Tests for adding and removing stops."""

    def test_add_single_stop(self, planner):
        """Scenario 1: Adding a stop creates new block with fields and remove button."""
        assert planner.get_stop_count() == 0

        planner.add_stop()
        assert planner.get_stop_count() == 1

        # Verify stop has input fields
        planner.set_stop_name(0, "Cuenca")
        planner.set_stop_distance(0, "170")

    def test_add_multiple_stops(self, planner):
        """Adding multiple stops works independently."""
        planner.add_stop()
        planner.add_stop()
        planner.add_stop()
        assert planner.get_stop_count() == 3

        # Set data for each stop
        planner.set_stop_name(0, "Cuenca")
        planner.set_stop_distance(0, "100")
        planner.set_stop_name(1, "Requena")
        planner.set_stop_distance(1, "80")
        planner.set_stop_name(2, "Utiel")
        planner.set_stop_distance(2, "60")

    def test_remove_single_stop(self, planner):
        """Removing a stop deletes only that stop, not others."""
        planner.add_stop()
        planner.add_stop()
        planner.add_stop()

        planner.set_stop_name(0, "Stop A")
        planner.set_stop_name(1, "Stop B")
        planner.set_stop_name(2, "Stop C")

        # Remove middle stop
        planner.remove_stop(1)
        assert planner.get_stop_count() == 2

        # Verify remaining stops still have their data
        names = planner.get_stop_names()
        assert "Stop A" in names
        assert "Stop C" in names
        assert "Stop B" not in names

    def test_remove_stop_does_not_affect_other_stops(self, planner):
        """Removing a stop doesn't affect sibling stops' data."""
        planner.add_stop()
        planner.add_stop()

        planner.set_stop_name(0, "First")
        planner.set_stop_distance(0, "50")
        planner.set_stop_name(1, "Second")
        planner.set_stop_distance(1, "75")

        # Remove first
        planner.remove_stop(0)

        # Second stop should still be there with original data
        assert planner.get_stop_count() == 1
        names = planner.get_stop_names()
        assert "Second" in names


class TestBasicCostCalculation:
    """Tests for cost calculation functionality."""

    @pytest.mark.parametrize(
        "start,end,distance,vehicle,expected_cost",
        [
            ("Madrid", "Valencia", "350", "bus", "€35.00"),  # 350 × 0.10
            ("Barcelona", "Madrid", "600", "car", "€120.00"),  # 600 × 0.20
            ("Paris", "Lyon", "500", "bike", "€25.00"),  # 500 × 0.05
        ],
    )
    def test_cost_calculation_happy_path(
        self, planner, start, end, distance, vehicle, expected_cost
    ):
        """Happy path: Basic calculation without stops."""
        planner.set_start(start)
        planner.set_end(end)
        planner.set_distance(distance)
        planner.select_vehicle(vehicle)

        planner.calculate_cost()

        result = planner.get_result_text()
        assert expected_cost in result
        assert distance in result
        assert vehicle in result

    def test_cost_calculation_with_stops(self, planner):
        """Cost includes main distance + all stop distances."""
        planner.set_start("Madrid")
        planner.set_end("Valencia")
        planner.set_distance("350")  # Main distance
        planner.select_vehicle("bus")

        # Add stops: 100 + 150 km
        planner.add_stop()
        planner.set_stop_name(0, "Cuenca")
        planner.set_stop_distance(0, "100")

        planner.add_stop()
        planner.set_stop_name(1, "Requena")
        planner.set_stop_distance(1, "150")

        # Total: 350 + 100 + 150 = 600 km
        # Cost: 600 × 0.10 = €60.00
        planner.calculate_cost()

        result = planner.get_result_text()
        assert "€60.00" in result
        assert "600.0 km" in result
        assert "Cuenca ➜ Requena" in result

    def test_result_format_has_two_decimals(self, planner):
        """Result cost is formatted with exactly two decimal places."""
        planner.set_start("A")
        planner.set_end("B")
        planner.set_distance("100")
        planner.select_vehicle("car")

        planner.calculate_cost()

        result = planner.get_result_text()
        # €20.00 format (two decimals)
        assert "€20.00" in result

    def test_result_shows_full_summary(self, planner):
        """Result displays km, vehicle, rate, and total."""
        planner.set_start("Start")
        planner.set_end("End")
        planner.set_distance("200")
        planner.select_vehicle("bike")

        planner.calculate_cost()

        result = planner.get_result_text()
        # Should contain all elements
        assert "km" in result
        assert "bike" in result
        assert "€" in result
        assert "@" in result  # rate indicator


class TestValidationAndErrors:
    """Tests for input validation and error handling."""

    def test_missing_start_point_shows_error(self, planner):
        """Missing start point shows validation error."""
        planner.set_start("")
        planner.set_end("Valencia")
        planner.set_distance("100")

        planner.calculate_cost()

        error = planner.get_error_text()
        assert "Starting Point is required" in error
        assert planner.get_result_text() == ""

    def test_missing_destination_shows_error(self, planner):
        """Missing destination shows validation error."""
        planner.set_start("Madrid")
        planner.set_end("")
        planner.set_distance("100")

        planner.calculate_cost()

        error = planner.get_error_text()
        assert "Destination is required" in error
        assert planner.get_result_text() == ""

    def test_missing_distance_shows_error(self, planner):
        """Missing or invalid distance shows error."""
        planner.set_start("Madrid")
        planner.set_end("Valencia")
        planner.set_distance("")

        planner.calculate_cost()

        error = planner.get_error_text()
        assert "Distance must be a non-negative number" in error
        assert planner.get_result_text() == ""

    def test_negative_distance_shows_error(self, planner):
        """Negative distance is rejected."""
        planner.set_start("Madrid")
        planner.set_end("Valencia")
        planner.set_distance("-50")

        planner.calculate_cost()

        error = planner.get_error_text()
        assert "Distance must be a non-negative number" in error

    def test_invalid_stop_distance_shows_error(self, planner):
        """Negative stop distance is caught."""
        planner.set_start("A")
        planner.set_end("B")
        planner.set_distance("100")

        planner.add_stop()
        planner.set_stop_distance(0, "-50")  # Number field rejects non-numeric, test negative

        planner.calculate_cost()

        error = planner.get_error_text()
        assert "Stop #1 distance must be non-negative" in error

    def test_error_clears_on_successful_recalculation(self, planner):
        """Errors clear when inputs are fixed and recalculated."""
        # First attempt: invalid
        planner.set_start("Madrid")
        planner.set_distance("-100")

        planner.calculate_cost()
        assert "Distance must be a non-negative number" in planner.get_error_text()

        # Fix and recalculate
        planner.set_distance("100")
        planner.set_end("Valencia")
        planner.select_vehicle("car")

        planner.calculate_cost()

        assert planner.get_error_text() == ""
        assert "€20.00" in planner.get_result_text()

    def test_multiple_errors_displayed_together(self, planner):
        """Multiple validation errors are shown together."""
        planner.set_start("")
        planner.set_end("")
        planner.set_distance("")

        planner.calculate_cost()

        error = planner.get_error_text()
        assert "Starting Point is required" in error
        assert "Destination is required" in error
        assert "Distance must be a non-negative number" in error


class TestUIConsistency:
    """Tests for UI consistency and state preservation."""

    def test_add_two_stops_remove_one_verify_data(self, planner):
        """Scenario 4: Adding 2 stops, removing 1, verifies remaining data."""
        # Add 2 stops
        planner.add_stop()
        planner.add_stop()

        planner.set_stop_name(0, "Stop One")
        planner.set_stop_distance(0, "100")
        planner.set_stop_name(1, "Stop Two")
        planner.set_stop_distance(1, "200")

        # Remove first stop
        planner.remove_stop(0)

        # Verify second stop's data is intact
        assert planner.get_stop_count() == 1
        names = planner.get_stop_names()
        distances = planner.get_stop_distances()

        assert "Stop Two" in names
        assert "200" in distances

    def test_stop_removal_does_not_affect_main_inputs(self, planner):
        """Removing stops doesn't clear main form inputs."""
        planner.set_start("Madrid")
        planner.set_end("Valencia")
        planner.set_distance("350")
        planner.select_vehicle("bus")

        planner.add_stop()
        planner.set_stop_name(0, "Stop")
        planner.set_stop_distance(0, "100")

        planner.remove_stop(0)

        # Main form should be unchanged
        page = planner.page
        assert page.input_value("#start") == "Madrid"
        assert page.input_value("#end") == "Valencia"
        assert page.input_value("#distance") == "350"
        assert planner.get_selected_vehicle() == "bus"

    def test_vehicle_selection_persists(self, planner):
        """Selected vehicle persists across stops management."""
        planner.set_start("A")
        planner.set_end("B")
        planner.set_distance("100")
        planner.select_vehicle("bike")

        planner.add_stop()
        planner.add_stop()
        planner.remove_stop(0)

        assert planner.get_selected_vehicle() == "bike"

    def test_calculation_with_empty_stop_names(self, planner):
        """Calculation works with stops that have no name."""
        planner.set_start("A")
        planner.set_end("B")
        planner.set_distance("100")
        planner.select_vehicle("car")

        planner.add_stop()
        planner.set_stop_distance(0, "50")
        # Don't set name - leave empty

        planner.calculate_cost()

        result = planner.get_result_text()
        # Should still calculate: 100 + 50 = 150 km × 0.20 = €30.00
        assert "€30.00" in result
        assert "150.0 km" in result
