from nicegui import app


class UserPreferencesRepository:

    CITY_KEY = "last_city"
    PARAMETER_KEY = "last_parameter"
    FAVORITES_KEY = "favorites"

    def get_last_city(self, default: str = "COPENHAGEN") -> str:
        return app.storage.user.get(self.CITY_KEY, default)

    def save_last_city(self, city: str) -> None:
        app.storage.user[self.CITY_KEY] = city

    def get_last_parameter(self, default: str = "CO2") -> str:
        return app.storage.user.get(self.PARAMETER_KEY, default)

    def save_last_parameter(self, parameter: str) -> None:
        app.storage.user[self.PARAMETER_KEY] = parameter

    def get_favorites(self) -> list[str]:
        return list(app.storage.user.get(self.FAVORITES_KEY, []))

    def add_favorite(self, city: str) -> None:
        favorites = self.get_favorites()

        if city not in favorites:
            favorites.append(city)
            app.storage.user[self.FAVORITES_KEY] = favorites

    def remove_favorite(self, city: str) -> None:
        favorites = self.get_favorites()

        if city in favorites:
            favorites.remove(city)
            app.storage.user[self.FAVORITES_KEY] = favorites