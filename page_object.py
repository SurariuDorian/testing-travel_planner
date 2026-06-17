"""
Page Object Model for Travel Planner application.
Encapsulates selectors and interactions with the cost calculator.
"""
from playwright.sync_api import Page, expect


class TravelPlannerPage:
    """Represents the Travel Planner application page."""

    def __init__(self, page: Page):
        self.page = page

    # ===== Selectors (IDs and Roles for stability) =====
    START_INPUT = "#start"
    END_INPUT = "#end"
    DISTANCE_INPUT = "#distance"
    VEHICLE_SELECT = "#vehicle"
    ADD_STOP_BTN = "#addStop"
    CALCULATE_BTN = "#calc"
    RESULT_DIV = "#result"
    ERRORS_DIV = "#errors"
    STOPS_CONTAINER = "#stops"

    # ===== Input Actions =====
    def set_start(self, location: str) -> None:
        """Set starting point."""
        self.page.fill(self.START_INPUT, location)

    def set_end(self, location: str) -> None:
        """Set destination."""
        self.page.fill(self.END_INPUT, location)

    def set_distance(self, distance: str) -> None:
        """Set distance in km."""
        self.page.fill(self.DISTANCE_INPUT, distance)

    def select_vehicle(self, vehicle: str) -> None:
        """Select vehicle type (car, bus, bike)."""
        self.page.select_option(self.VEHICLE_SELECT, vehicle)

    def get_selected_vehicle(self) -> str:
        """Get currently selected vehicle."""
        return self.page.input_value(self.VEHICLE_SELECT)

    # ===== Stops Management =====
    def add_stop(self) -> None:
        """Click 'Add Another Stop' button."""
        self.page.click(self.ADD_STOP_BTN)

    def get_stop_count(self) -> int:
        """Get number of current stops."""
        stops = self.page.locator(".stop")
        return stops.count()

    def set_stop_name(self, stop_index: int, name: str) -> None:
        """Set stop name by index (0-based)."""
        stop = self.page.locator(".stop").nth(stop_index)
        stop.locator(".stopName").fill(name)

    def set_stop_distance(self, stop_index: int, distance: str) -> None:
        """Set stop distance by index (0-based)."""
        stop = self.page.locator(".stop").nth(stop_index)
        stop.locator(".stopDist").fill(distance)

    def remove_stop(self, stop_index: int) -> None:
        """Remove a stop by index (0-based)."""
        stop = self.page.locator(".stop").nth(stop_index)
        stop.locator(".remove").click()

    def get_stop_names(self) -> list:
        """Get all stop names."""
        names = []
        for i in range(self.get_stop_count()):
            stop = self.page.locator(".stop").nth(i)
            value = stop.locator(".stopName").input_value()
            names.append(value)
        return names

    def get_stop_distances(self) -> list:
        """Get all stop distances as strings."""
        distances = []
        for i in range(self.get_stop_count()):
            stop = self.page.locator(".stop").nth(i)
            value = stop.locator(".stopDist").input_value()
            distances.append(value)
        return distances

    # ===== Calculation & Results =====
    def calculate_cost(self) -> None:
        """Click Calculate Cost button."""
        self.page.click(self.CALCULATE_BTN)

    def get_result_text(self) -> str:
        """Get result summary text."""
        return self.page.text_content(self.RESULT_DIV) or ""

    def get_error_text(self) -> str:
        """Get error message text."""
        return self.page.text_content(self.ERRORS_DIV) or ""

    def wait_for_result(self, timeout: int = 5000) -> None:
        """Wait for result to appear."""
        expect(self.page.locator(self.RESULT_DIV)).to_contain_text(
            ["€", "km"], timeout=timeout
        )

    def wait_for_error(self, timeout: int = 5000) -> None:
        """Wait for error to appear."""
        expect(self.page.locator(self.ERRORS_DIV)).not_to_be_empty(timeout=timeout)

    # ===== Utility Methods =====
    def clear_all_inputs(self) -> None:
        """Clear all input fields."""
        self.page.fill(self.START_INPUT, "")
        self.page.fill(self.END_INPUT, "")
        self.page.fill(self.DISTANCE_INPUT, "")

    def take_screenshot(self, name: str) -> None:
        """Take a screenshot for debugging."""
        self.page.screenshot(path=f"test_artifacts/{name}.png")
