from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from .models import Travel, TravelLocation
import json


class TravelConsumer(AsyncWebsocketConsumer):

    async def connect(self):

        self.travel_id = self.scope["url_route"]["kwargs"]["travel_id"]

        self.room_group_name = f"travel_{self.travel_id}"

        user = self.scope.get("user")

        print("CONNECT USER:", user)
        print("TRAVEL ID:", self.travel_id)

        if not user or not user.is_authenticated:
            print("NOT AUTHENTICATED")
            await self.close(code=4001)
            return

        allowed = await self.user_can_join(
            user.id,
            self.travel_id
        )

        print("ALLOWED:", allowed)

        if not allowed:
            print("ACCESS DENIED")
            await self.close(code=4003)
            return

        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()

        print("CONNECTED SUCCESSFULLY")

    async def disconnect(self, close_code):

        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

        print("DISCONNECTED:", close_code)

    async def receive(self, text_data):
        print("RECEIVED:", text_data)

        try:
            data = json.loads(text_data)

            lat = float(data["lat"])
            lng = float(data["lng"])

            print("LAT:", lat)
            print("LNG:", lng)

            await self.save_location(
                self.travel_id,
                lat,
                lng
            )

            print("GROUP SEND")

            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    "type": "location_update",
                    "lat": lat,
                    "lng": lng,
                }
            )

        except Exception as e:
            print("RECEIVE ERROR:", e)

    async def location_update(self, event):

        print(
            "LOCATION UPDATE",
            self.channel_name,
            event
        )

        await self.send(
            text_data=json.dumps({
                "lat": event["lat"],
                "lng": event["lng"],
            })
        )

    @database_sync_to_async
    def user_can_join(self, user_id, travel_id):

        try:
            travel = Travel.objects.select_related(
                "user",
                "driver"
            ).get(id=travel_id)

            print("WS USER ID:", user_id)
            print("TRAVEL USER ID:", travel.user_id)
            print("TRAVEL DRIVER ID:", travel.driver_id)

            if travel.user_id == user_id:
                print("PASSENGER MATCH")
                return True

            if travel.driver_id == user_id:
                print("DRIVER MATCH")
                return True

            print("NO MATCH")
            return False

        except Travel.DoesNotExist:
            print("TRAVEL NOT FOUND")
            return False

    @database_sync_to_async
    def save_location(self, travel_id, lat, lng):

        try:

            travel = Travel.objects.get(
                id=travel_id
            )

            TravelLocation.objects.create(
                route=travel,
                lat=lat,
                lng=lng
            )

        except Travel.DoesNotExist:
            pass
