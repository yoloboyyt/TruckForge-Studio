from ets2.trucks.scania.scania_s import SCANIA_S


class TruckManager:

    def __init__(self):

        self._trucks = {}

        self.register(SCANIA_S)

    # -------------------------------------------------
    # Register
    # -------------------------------------------------

    def register(self, truck):

        self._trucks[truck.id] = truck

    # -------------------------------------------------
    # Get
    # -------------------------------------------------

    def get(self, truck_id):

        return self._trucks.get(truck_id)

    # -------------------------------------------------
    # All Trucks
    # -------------------------------------------------

    def all(self):

        return list(self._trucks.values())

    # -------------------------------------------------
    # Names
    # -------------------------------------------------

    def names(self):

        return [truck.name for truck in self._trucks.values()]

    # -------------------------------------------------
    # Exists
    # -------------------------------------------------

    def exists(self, truck_id):

        return truck_id in self._trucks

    # -------------------------------------------------
    # Count
    # -------------------------------------------------

    def count(self):

        return len(self._trucks)
